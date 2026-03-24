import pandas as pd

# Load the dataset
df = pd.read_csv('Dataset.csv')

# Get some real phishing URLs from the dataset
phishing_urls = df[df['Type'] == 1]['url'].head(20).tolist()
legitimate_urls = df[df['Type'] == 0]['url'].head(10).tolist()

# Write to file
with open('REAL_TEST_URLS.txt', 'w') as f:
    f.write("="*80 + "\n")
    f.write("REAL PHISHING URLs from Training Dataset\n")
    f.write("="*80 + "\n\n")
    f.write("Use these URLs to test PhishGuard AI - they are CONFIRMED PHISHING sites:\n\n")
    
    for i, url in enumerate(phishing_urls[:10], 1):
        f.write(f"{i}. {url}\n")
    
    f.write("\n" + "="*80 + "\n")
    f.write("REAL LEGITIMATE URLs from Training Dataset\n")
    f.write("="*80 + "\n\n")
    f.write("Use these URLs to test PhishGuard AI - they are CONFIRMED SAFE sites:\n\n")
    
    for i, url in enumerate(legitimate_urls[:5], 1):
        f.write(f"{i}. {url}\n")
    
    f.write("\n" + "="*80 + "\n")

print("Real test URLs extracted from dataset!")
print("Check REAL_TEST_URLS.txt for confirmed phishing and legitimate URLs")
