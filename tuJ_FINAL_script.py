# Jade Tu
# FINAL
# 12/11/2026

# Import modules
import bs4
import nltk
from prettytable import PrettyTable
import requests
import re
from urllib.parse import urlparse, urljoin

# Store the website to be scraped in a variable
webURL = "https://casl.website/"

# Patterns
zipPatt = re.compile(r'\d{5}(?:-\d{4})?')
phonePatt = re.compile(r'\(?\d{3}\)?-? *\d{3}-? *-?\d{4}')

# Get a response from the website
response = requests.get(webURL)

if response.status_code == 200:
    print("Website Connection Successful")
    # Store HTML into soup object
    soup = bs4.BeautifulSoup(response.text, "html.parser")
    webTitle = soup.title.text
else:
    print("Website Connection Failure")

# All text
allPagesText = ""

# Links
webLinks = soup.find_all("a")
webImages = soup.find_all("img")

visitedUrls = {webURL}
uniqueLinks = {webURL}
urlsToVisit = []

# Images
uniqueImages = set()

# Numbers
uniqueNumbers = set()

# Zips
uniqueZips = set()

# Words
uniqueWords = set()

# Verbs
uniqueVerbs = set()
verbTags = ['VB', 'VBD', 'VBG', 'VBN', 'VBZ', 'VBP']

# Nouns
uniqueNouns = set()
nounTags = ['NN', 'NNS', 'NNP', 'NNPS']

for image in webImages:
    src = image.get("src")

    if src is not None:
        fullURL = urljoin(webURL, src)
        uniqueImages.add(fullURL)

text = response.text
uniqueNumbers.update(phonePatt.findall(text))
uniqueZips.update(zipPatt.findall(text))

allPagesText += soup.get_text(" ", strip=True) + " "

for link in webLinks:
    href = link.get("href")
    if href is not None:
        # Make a full link first
        fullURL = urljoin(webURL, href)

        # Parse URL
        parsedURL = urlparse(fullURL)

        # Check if URL is part of the domain
        if parsedURL.netloc == "casl.website" and fullURL not in uniqueLinks:
            # Add URL to the sets
            uniqueLinks.add(fullURL)
            urlsToVisit.append(fullURL)

while urlsToVisit:
    url = urlsToVisit.pop(0)

    if url not in visitedUrls:
        visitedUrls.add(url)

        response = requests.get(url)

        if response.status_code == 200:
            soup = bs4.BeautifulSoup(response.text, "html.parser")
            webLinks = soup.find_all("a")
            webImages = soup.find_all("img")

            for link in webLinks:
                href = link.get("href")

                if href is not None:
                    # Make a full link first
                    fullURL = urljoin(url, href)

                    # Parse URL
                    parsedURL = urlparse(fullURL)

                    # Check if URL is part of the domain
                    if parsedURL.netloc == "casl.website" and fullURL not in uniqueLinks:
                        # Add URL to the sets
                        uniqueLinks.add(fullURL)
                        urlsToVisit.append(fullURL)

            for image in webImages:
                src = image.get("src")

                if src is not None:
                    fullURL = urljoin(url, src)
                    uniqueImages.add(fullURL)

            text = response.text
            uniqueNumbers.update(phonePatt.findall(text))
            uniqueZips.update(zipPatt.findall(text))

            allPagesText += soup.get_text(" ", strip=True) + " "

""" EXTRACTING THE TEXT """
# Process text
tokens = nltk.word_tokenize(allPagesText)
words = nltk.FreqDist(tokens)
taggedWords = nltk.pos_tag(tokens)

# Create unique vocabulary
for word in words:
    if word.isalpha():
        uniqueWords.add(word.lower())

# Create possible verbs
for word in taggedWords:
    if word[1] in verbTags:
        uniqueVerbs.add(word[0].lower())

# Create possible nouns
for word in taggedWords:
    if word[1] in nounTags:
        uniqueNouns.add(word[0].lower())

""" FORMATTING THE TABLES """
# Format unique URLs
linkTable = PrettyTable(["Unique URLs"])
for url in uniqueLinks:
    linkTable.add_row([url])
linkTable.align = "l"

# Format unique images
imageTable = PrettyTable(["Unique Images"])
for img in uniqueImages:
    imageTable.add_row([img])
imageTable.align = "l"

# Format phone numbers
numbersTable = PrettyTable(["Unique Numbers"])
for number in uniqueNumbers:
    numbersTable.add_row([number])
numbersTable.align = "l"

# Format zip codes
zipsTable = PrettyTable(["Unique Zipcodes"])
for zip in uniqueZips:
    zipsTable.add_row([zip])
zipsTable.align = "l"

# Format vocabulary
wordsTable = PrettyTable(["Unique Vocabulary"])
for word in uniqueWords:
    wordsTable.add_row([word])
wordsTable.align = "l"

# Format verbs
verbsTable = PrettyTable(["Possible Verbs"])
for verb in uniqueVerbs:
    verbsTable.add_row([verb])
verbsTable.align = "l"

# Format nouns
nounsTable = PrettyTable(["Possible Nouns"])
for noun in uniqueNouns:
    nounsTable.add_row([noun])
nounsTable.align = "l"

# Print tables
print(linkTable)
print()

print(imageTable)
print()

print(numbersTable)
print()

print(zipsTable)
print()

print(wordsTable)
print()

print(verbsTable)
print()

print(nounsTable)
print()
