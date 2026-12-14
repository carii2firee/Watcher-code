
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

percent = "%"


# Look for a way to populate the keywords with the keywords, and see if they can be found in the future.
words_structure = {

    "agree": {

        "keywords": [
            f"100{percent}",
            "certain",
            "confident",
            "for sure",
            "without a doubt",
            "absolutely",
            "definitely",
            "totally",
            "completely",
            "guaranteed",
            # added: article-style high-commitment language
            "certainly",
            "undeniably",
            "unquestionably",
            "undoubtedly",
            "beyond doubt",
            "no doubt",
            "clearly",
            "obviously",
            "evidently",
            "proven",
            "proves",
            "demonstrates",
            "demonstrated",
            "confirms",
            "well-documented",
            "always",
            "never",
            "without exception",
            "in every case",
            "inevitably",
        ]
    },
    "neutral": {
        "keywords": [
            "not quite sure",
            "uncertain",
            "likely",
            "probably",
            "almost certain",
            "possibly",
            "maybe",
            "potentially",
            # added: article-style hedges
            "may",
            "might",
            "could",
            "perhaps",
            "suggests",
            "suggest",
            "appears",
            "seems",
            "seemingly",
            "tends to",
            "often",
            "generally",
            "usually",
            "mostly",
            "typically",
            "arguably",
            "has the potential to",
            "have the potential to",
            "is expected to",
            "is projected to",
            "according to",
            "reportedly",
            "allegedly",
            "linked to",
            "associated with",
            "evidence is mixed",
            "evidence seems mixed",
        ]
    },
    "disagree": {
        "keywords": [
            "unlikely",
            "nope",
            "not sure",
            "i dont know",
            "i don't know",
            "not certain",
            "not really sure",
            "probably not",
            "questionable",
            # added: doubt / denial in article prose
            "doubtful",
            "dubious",
            "improbable",
            "implausible",
            "unproven",
            "unsubstantiated",
            "unverified",
            "disputed",
            "contested",
            "debunked",
            "no evidence",
            "little evidence",
            "no proof",
            "not supported",
            "remains unclear",
            "cannot be confirmed",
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
        incap_count = 0
        keyword_found = []

        for i, data in enumerate(total_web_results, 1):



            # ========== URL PARSING SECTION =========

            parse_url = urlparse(data.get("link"))

            if parse_url.scheme not in ("http", "https"):
                continue


            # Save the normalized url inside the cached set to prevent duplicates from being processed.
            url_normalized = self.normalize_url(parse_url)
            
            if url_normalized in seen_urls:
                continue

            seen_urls.add(url_normalized)

            # Validate and deduplicate before making requests.
            if not isinstance(url_normalized, str) or not normalize_url:
                continue


            #print(f"Seen url currently has stored -> {seen_urls}")


            # ========== TRAFIL SECTION =========
            trafil_url = fetch_url(url_normalized)

            if not trafil_url:
                print("Sorry it's likely the normalized url's website blocked text extraction - e.g marked as bot. ")
                continue
            
            extract_trafil = extract(trafil_url)

            if extract_trafil is None:
                continue

            # =======================================
            #print(f"EXTRACTED SERPAPI URL TEXT WITH TRAFIL -> {extract_trafil}")

            # Send out a request to grab the url but dont allow any re-directs.
            url_response = requests.get(url_normalized, allow_redirects=False, timeout=8)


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


                #print(f"Data returned from page_text -> {url_normalized} iteration #{i}")
                if not isinstance(trafil_text, str):
                    continue


                # Implement the closest sentences inside of link storage so that it can be displayed on the UI.
                # Already added it inside the link storage just append it to a dom element on the front-end.

                if "Incapsula incident ID" in trafil_text:
                    print("Incapsula Error has occured!")
                    incap_count += 1
                    continue

                closest_sentences = self.closest_sentences(trafil_text, user_claim)
    
                # Variable which calls context extraction from a method inside the class for modularity.
                context_text_extraction, claim_found = self.returned_passage_context(trafil_text, user_claim)
                

                if context_text_extraction != None and claim_found:
                    context = context_text_extraction




                    # ========== Context extraction/context evaluation section ==========
                    for level_box, keywords_box in words_structure.items():
                        for keywords in keywords_box["keywords"]:


                            # Set the words inside the context inside the data structure to then be able to scan this structure for simmilar
                            
                            # Find keywords inside of the corpus of text and the context extracted and.
                            keyword_index = context_text_extraction.lower().find(keywords.lower())
                            context_index = context.lower().find(keywords.lower())

                
                            if keyword_index != -1:
                                keyword_found = f"{keywords} found at level ->{level_box} inside of the context extracted from the url -> {url_normalized} "
                            
                            if context_index != -1:
                                keyword_found = f"{keywords} found at level -> {level_box} inside of the context extracted from the url -> {url_normalized} "
                        
                            # Else catch if both indexes return -1.

                            else:
                                keyword_found = f"Error, no relevent keyword found!"

                    # ========== END OF KEYWORD SEARCH SECTION ==========

                else:
                    # Return if the claim is none or false.
                    context = None
                        
                # Change the link storage data structure later
                link_storage.append({

                    # Index into the boxes of both the key value pairs. 
                    "url": url_normalized if url_normalized else "No url could be extracted",
                    "context": context if context not in (None, "") else "For this iteration context returned None, please check url for source content!",
                    # Make closest return none if a score doesnt reach above the current 65 score range.
                    "closest_sentences": closest_sentences  
                    if closest_sentences else "There weren't any high enough matches, tune weightings if you want a response",
                })

                # Return all of the relevent urls inside of link storage.
                print(f"Link storage currently has stored -> {seen_urls}")
                    
                   


            # Exception comment  that handles any errors that could be caught within the try, except block.
            except Exception as error:
                print(f"Source extraction failed for {url_normalized}: {error}")
                continue
                                

                        
        # Find the specific text entered inside of the url.
        return {
            # Newly implemented key value pairs call through front-end if you need the data.
            "search_results_count": len(total_web_results),
            "successfully_extracted": len(link_storage),
            "forbidden_errors": forbidden_url if forbidden_url > 0 else "No forbidden errors detected",
            "incapsula_errors": incap_count if incap_count > 0 else "No incapsula errors detected",
    


            # You just changed the text inside ceertainty words and the key.

            # Old already implemented key value pairs.
            "claim": f"Claim found from client: {user_claim}",
            "redirects": f"Total 403 forbidden errors found -> {forbidden_url}",
            "source": link_storage,
            "results": f"Total web results found to claim: [{user_claim}] -> [{total_sources}] level associated -> {keyword_found} ",
            "status": "Analysis Completed",
        }


    # Test code written by claude to check what number the sentences in a article align with the user claim.
    def closest_sentences(self, text, claim, max_matches=6):

        # Check if the sentence is greater than 20 words to make sure the text isnt to short.
        sentences = [s for s in re.split(r'(?<=[.!?])\s+', text) if len(s) > 20]
        scored = sorted(((fuzz.token_set_ratio(claim, s), s) for s in sentences), reverse=True)
   
        for score, s in scored[:max_matches]:
            print(f"{score:.2f}  {s[:80]}")
            return [s for score, s in scored[:max_matches] if score > 75]
        return None
    
    
    # Context extraction function.
    def returned_passage_context(self, trafil_text, claim, context_length=500):
        text_lowercase = trafil_text.lower()
        claim_index = text_lowercase.find(claim.lower())

        if claim_index != -1:
            return trafil_text[max(0, claim_index - context_length): claim_index + len(claim) + context_length], True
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
