
from flask import Flask, jsonify, request
from urllib.parse import urlparse, urlunparse
import re
from trafilatura import fetch_url, extract
import requests
import serpapi
import os
from dotenv import load_dotenv


# Test library to match sentences to percentage matches to the original claim.
from rapidfuzz import fuzz

''' Note to future Shacarion - Know that any url going through normalize_url should be parsed through urlparse so that
    normalize_url can safely unparse it and normalize the structure effenciently.'''


# App.route instance.
app = Flask(__name__)

load_dotenv()
api_key = os.getenv("SERP_API_KEY")

# SerpAPI initialization.
client = serpapi.Client(api_key=api_key)


# Certainty keywords that hold the keywords found inside the context.
percent = "%"

certainty_words = {
            "high": {
                "keywords": [
                    f"100{percent}",
                    "certain",
                    "confident",
                    "for sure",
                    "without a doubt",
                    "positive",
                    "absolutely",
                    "definitely",
                    "totally",
                    "completely",
                    "guaranteed",
                ]
            },
            "mid": {
                "keywords": [
                    "not quite sure",
                    "uncertain",
                    "likely",
                    "probably",
                    "almost certain",
                    "possibly",
                    "maybe",
                    "potentially",
                ]
            },
            "low": {
                "keywords": [
                    "unlikely",
                    "nope",
                    "not sure",
                    "i dont know",
                    "not certain",
                    "not really sure",
                    "probably not",
                    "questionable",
                    "no",
                    "negative",
                ]
            },
        }


# URL watch class which controls the url and text conversion.
class URLWATCH:

    # Analysis class function which takes in both the url and text as param. (self, url, text):
    def analysis(self, url, text):


        # Determine whether the submitted input is a URL.
        parsed_url = urlparse(url.strip())
        normalize_url = self.normalize_url(parsed_url)


        if not normalize_url or not parsed_url:

            return {
                "response": "Invalid URL type entered.",
                "status": "Sequence could not be completed."
            }
        
        # Leave this commented out for now to see if the returned values can actually be displayed.
        # returned_words = extract_webpage_text(url.strip()) or ""

        # Return the user claim stripped and lowered.
        user_claim = text.lower().strip()

        # Results that are used for the serpAPI 
        results = client.search({
            "q": user_claim,
            "engine": "google",
            "location": "Austin, Texas, United States",
            "google_domain": "google.com",
            "hl": "en",
            "gl": "us",
        })


        # get inside of the organic results data structure.
        total_web_results = results.get("organic_results", []) or  []

        total_sources = len(total_web_results)

        link_storage = []
        seen_urls = set()
        forbidden_url = 0

        for i, data in enumerate(total_web_results, 1):



            # ========== URL PARSING SECTION =========
            loop_url = urlparse(data.get("link"))

            if loop_url.scheme not in ("http", "https"):
                continue

            url_source = data.get("link")


            # Save the normalized url inside the cached set to prevent duplicates from being processed.
            url_normalized = self.normalize_url(loop_url)
            if not isinstance(url_normalized, str):
                continue
            if url_normalized in seen_urls:
                continue
            seen_urls.add(url_normalized)




            # Validate and deduplicate before making requests.
            if not isinstance(url_source, str) or not normalize_url:
                continue


            #print(f"Seen url currently has stored -> {seen_urls}")


            # ========== TRAFIL SECTION =========
            trafil_url = fetch_url(url_source)

            if not trafil_url:
                print("Sorry couldnt fetch the url given! ")
                continue
            
            extract_trafil = extract(trafil_url)

            if extract_trafil is None:
                continue

            # =======================================
            #print(f"EXTRACTED SERPAPI URL TEXT WITH TRAFIL -> {extract_trafil}")

            # Send out a request to grab the url but dont allow any re-directs.
            url_response = requests.get(url_source, allow_redirects=False, timeout=8)


            # ========== Check for redirect section =================
            if url_response.status_code in (301, 302, 303, 307, 308):
                trafil_text = url_response.headers.get("Location")
                forbidden_url += 1
        
    
            elif url_response.status_code != 200:
                continue 

            else:
                print("No status code errors.")

            # =======================================================


            try:
                # Let the redirected url establish which form of text extraction should occur.
                if trafil_url:
                    trafil_text = extract_trafil

                #print(f"Data returned from page_text -> {url_source} iteration #{i}")

                if not isinstance(trafil_text, str):
                    continue


                # Implement the closest sentences inside of link storage so that it can be displayed on the ui.
                # Already added it inside the link storage just append it to a dom element on the front-end.
                closest_sentences = self.closest_sentences(trafil_text, user_claim)
    
                # Variable which calls context extraction from a method inside the class for modularity.
                context_extraction, claim_found = self.find_passage(trafil_text, user_claim)

                if context_extraction != None and claim_found == True:
                    context = context_extraction
                else:
                    # Return if the claim is none or false.
                    context = None

                if context == None or closest_sentences == None:
                    continue
                        

                # Change the link storage data structure later
                link_storage.append({

                    "url": url_source,
                    "context": context,
                    "closest_sentences": f"Evidence that has similar content to the claim:   {closest_sentences}" if closest_sentences else "No sentences that are similar to the claim could be found. \n inside of extracted article above",
                })
                    
                   


            # Exception comment  that handles any errors that could be caught within the try, except block.
            except Exception as error:
                print(f"Source extraction failed for {url_source}: {error}")
                continue
                                

                        
        # Find the specific text entered inside of the url.
        return {
            # Newly implemented key value pairs call through front-end if you need the data.
            "search_results_count": len(total_web_results),
            "successfully_extracted": len(link_storage),
            "forbidden_errors": forbidden_url,


            # You just changed the text inside ceertainty words and the key.

            # Old already implemented key value pairs.
            "claim": f"Claim found from client: {user_claim}",
            "redirects": f"Total 403 forbidden errors found -> {forbidden_url}",
            "source": link_storage,
            "results": f"Total web results found to claim: [{user_claim}] -> [{total_sources}]",
            "status": "Analysis Completed",
        }


    # Test code written by claude to check what number the sentences in a article align with the user claim.
    def closest_sentences(self, text, claim, max_matches=6):
        sentences = [s for s in re.split(r'(?<=[.!?])\s+', text) if len(s) > 20]

        scored = sorted(((fuzz.token_set_ratio(claim, s), s) for s in sentences), reverse=True)

        for score, s in scored[:max_matches]:
            print(f"{score:.1f}  {s[:80]}")
        return [s for score, s in scored[:max_matches] if score > 65]
    
    
    # Context extraction function.
    def find_passage(self, text, claim, context_length=500):
        text_lowercase = text.lower()
        claim_index = text_lowercase.find(claim)

        if claim_index != -1:
            return text[max(0, claim_index - context_length): claim_index + len(claim) + context_length], True
        return None, False
    

    @staticmethod
    def normalize_url(n):
        parsed_url = n

        return urlunparse((
            parsed_url.scheme.lower(),
            parsed_url.netloc.lower(),
            parsed_url.path.rstrip("/"),
            "",
            "",
            "",
              
    ))




    # Function that relies identifying the structure of the data entering, whether its text or a url.
    def url_structure(self, url, text):

        if not url or not url.strip():

            return {
                "error": "No input string provided",
                "response": "Error: The URL data does not contain the proper format (e.g http). ",
                "status": "Analysis could not be completed because of url.",
            }

        if not isinstance(text, str) or not text.strip():

            return {
                "error": "The input is not valid text",
                "context": "No context has been gained",
                "response": "Error: The entry was not valid string type.",
                "status": "Analysis could not be completed because of text."
            }

        return self.analysis(url, text)


# The endpoint for watcher2.py that can intake both the text and url data entered.
@app.route("/api/url", methods=["POST"])

# Def function.
def main():

    data = request.get_json(silent=True) or {}

    text_input = data.get("text")
    print(f"Text input received: {text_input}")
    url_input = data.get("url")
    print(f"URL input received: {url_input}")

    watch = URLWATCH()

    watcher_response = watch.url_structure(url_input, text_input)

    return jsonify(watcher_response)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
