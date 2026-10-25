
from flask import Flask, jsonify, request
from webpage_reader import extract_webpage_text
from urllib.parse import urlparse


""" Watch module for analyzing text and detecting persuasion keywords. IF the keyword passes the len of 1 then it is coonsidered
a sentence that has high level of persuasion. IF it doesnt then simply return that not enough data was provided to give a proper analysis. """


app = Flask(__name__)

# Watch module 1 keyword detection.
class Watch:

    # Analyzes text and returns structured metadata + message
    def analysis(self, n):

        percent = "%"
        
        certainty_words = {
            "high": {
                "keywords": [
                    f" 100{percent}",
                    f"i am 100{percent}",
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
                    "I dont know",
                    "not certain",
                    "not really sure",
                    "probably not",
                    "questionable",
                    "no",
                    "negative",
                ]
            },
        }


        ''' Pathway designed explcitely for URL analysis based on the URL that the client entered.'''
        parsed = urlparse(n.strip())


        if parsed.scheme in ("http", "https") and parsed.netloc:

            # Extract the users URL if it is present.

            webpage_text = extract_webpage_text(n)


            # Extract the specific level and keywords that match whatever the user's input is.
            for level, words in certainty_words.items():
                keyword_match = [word for word in words["keywords"] if word in webpage_text]

                if any(keyword in webpage_text for keyword in words["keywords"]): 

                    text = webpage_text

                    keyword_string = " ".join(keyword_match)
                    index = text.lower().find(keyword_string.lower())

                    if index != -1:
                        start = max(0, index - 100)
                        end = min(len(text), index + len(keyword_match) + 100)

                        context = text[start:end]

                        print(context)

                        
        
                    print(f"Level initiated: {level}")
                    print(f"Matched cues: {keyword_match}")

                    if level == "low":
                        return {
                            "level": level,
                            "cues_detected": keyword_match,
                            "text": False,
                            "context": f"Context detected around the matching keyword: {context}",
                            "location": f" Article published by: {parsed.netloc}",
                            "response": f"The information entered shows signs of potential persuasion language: lvl detected - {level}, keywords triggered - {keyword_match}",
                        }
        
                    if level == "mid" or level == "high":
                        return {
                        "level": level,
                        "cues_detected": keyword_match,
                        "text": False,
                        "context": f"Context detected around the matching keyword: {context}",
                        "location": f" Article published by: {parsed.netloc}",
                        "response": f"The text contains the certainty word: {keyword_match}, lvl inferred - {level}, further analysis is recommended." + "\n" +
                         "This alone isn't a valid sign of persuasion language ",
                }



                
        
            return {
                "level": "low",
                "cues_detected": [],
                "text": False,
                "response": "No signs of AI transformation detected.",
            }



        

        # Text pathway designed explicitly for text analysis that the user has entered.
        elif isinstance(n, str):
            text_lower = n.lower()   
            for level, key_words in certainty_words.items():

                if any(keyword in text_lower for keyword in key_words["keywords"]):

                    keyword_match = [word for word in key_words["keywords"] if word in text_lower]

                    print(f"Level initiated: {level} Keyword detected: {keyword_match}")

                    if len(keyword_match) > 1:

                        return {
                            "level": level,
                            "cues_detected": keyword_match,
                            "is_text": True,
                            "response": f"The information entered shows signs of user persuasion potential: lvl - {level}, keywords identified - {keyword_match}",
                        }
       
      
                    else:

                        return {
                            "level": "low",
                            "is_text": False,
                            "response": "To little evidence was found to give a proper analysis.",
                    }


        

    # Main function that routes the user to a specific analysis
    def structure(self, n):
    
        if isinstance(n, str):
            return self.analysis(n)
        else:
            return {
                "error": "No input string provided",
                "level": "none",
                "has_transformation": False,
                "response": "Error: Empty text payload",
            }


@app.route("/api/watch")
def main():
    text = request.args.get("input")
    url = request.args.get("urlData")

    split_data = text.split() if text else []

    # Debug print.
    print(text) # The normal text data coming from the front-end.
    print(split_data) # SPlit data 
    print(url) # This will tell me what is happenign to the URL data.

    watch = Watch()

    # watch.structure(url) now returns a dictionary, so jsonify handles it cleanly
    if text and len(split_data) > 1:
        return jsonify(watch.structure(text))
    elif url:
        return jsonify(watch.structure(url))
    else:
        return jsonify({
            "level": "none",
            "has_transformation": False,
            "response": "Error: Please make sure the information you entered has a length greater than 1 word.",
        }), 400



if __name__ == "__main__":
    app.run(debug=True, port=5000)
