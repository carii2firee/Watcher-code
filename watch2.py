
from flask import Flask, jsonify, request
from webpage_reader import extract_webpage_text
from urllib.parse import urlparse
import requests
import serpapi


# App.route instance.
app = Flask(__name__)


# SerpAPI initialization.
client = serpapi.Client(api_key="c033667c548c3936f1f707aa6fb8ef5dbdc0dcd6d5f9e7d29f7723717f6ecde5")


# URL watch class which controls the url and text conversion.
class URLWATCH:

    # Analysis class function which takes in both the url and text as param. (self, url, text):
    def analysis(self, url, text):


        # Determine whether the submitted input is a URL.
        parsed_url = urlparse(url.strip())

        is_url = parsed_url.scheme in ("http", "https")

        if not is_url:
            print("Error: The entry does not contain valid URL components. ")

        
        # Leave this commented out for now to see if the returned values can actually be displayed.
        # returned_words = extract_webpage_text(url.strip()) or ""

        # Return the conjoined clim using the returned words.
        conjoined_claim = text.strip()

        # Results that are used for the serpAPI 
        results = client.search({
            "q": conjoined_claim,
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
        redirects_found = 0


        for i, data in enumerate(total_web_results, 1):

            # Look into the 302 Moved stasu code when fetching the url content.
            url_source = data.get("link")

            # Send out a request to grab the url but dont allow any re-directs.
            url_response = requests.get(url_source, allow_redirects=False)


            # Check URL response for a status code, and if it returns then we re-establish the link to search
            if url_response.status_code in (301, 302, 303, 307, 308):
                redirected_url = url_response.headers.get("Location")
                redirects_found += 1
            else:
                direct_url = url_source


            if not url_source or url_source in seen_urls:
                continue


            seen_urls.add(url_source)


            try:

                # Let the redirected url establish which form of text extraction should occur.
                if redirected_url:
                    page_text = extract_webpage_text(redirected_url.strip())
                else:
                    page_text = extract_webpage_text(direct_url.strip())


                print(f"Data returned from page_text -> {url_source} iteration #{i}")

                if not isinstance(page_text, str) or not page_text:
                    continue

                # Find the submitted claim in this source.
                index = page_text.lower().find(conjoined_claim.lower())

                # Only collect context if the claim was found.
                if index != -1:

                    # Change the link storage data structure later
                    link_storage.append({
                        "url": url_source,
                        "context": context,
                    })

                else:

                    start = max(0, index - 100)
                    
                    end = min(
                        len(page_text),
                        index + len(conjoined_claim) + 100
                    )
                    
                    context = page_text[start:end]
                    print(f"Context return -> {context} for iteration #{i}")


                    link_storage.append({
                        "url": url_source,
                        "context": context,
                    })

                   


            # Exception comment  that handles any errors that could be caught within the try, except block.
            except Exception as error:
                print(f"Source extraction failed for {url_source}: {error}")
                continue
                                

                        
        # Find the specific text entered inside of the url.
        return {
            "claim": conjoined_claim,
            "response": f"Claimed found inside URL -> [{parsed_url.netloc}] towards user claim: [{conjoined_claim}]",
            "source": link_storage,
            "redirects": f"Redirects found (301-308) inclusive: {redirects_found}",
            "search_results": f"Total web results found to claim: [{conjoined_claim}] -> [{total_sources}]",
            "status": "Analysis Completed",
        }
    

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

    if "error" in watcher_response:
        return jsonify(watcher_response), 400

    return jsonify(watcher_response)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
