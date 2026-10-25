
from flask import Flask, jsonify, request
from webpage_reader import extract_webpage_text
from urllib.parse import urlparse



app = Flask(__name__)

# Watch module 1 keyword detection.
class Watch:

    # Analyzes text and returns structured metadata + message
    def analysis(self, n):

        
        certainty_words = {
            "high": {
                "keywords": [
                    "certain",
                    "100%",
                    "for sure",
                    "without a doubt",
                    "positive",
                    "absolutely",
                    "definitely",
                    "totally",
                ]
            },
            "mid": {
                "keywords": [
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
        
                    print(f"Level initiated: {level}")
                    print(f"Matched cues: {keyword_match}")
        
                    
                    return {
                        "level": level,
                        "cues_detected": keyword_match,
                        "text": False,
                        "response": f"The information entered shows signs of AI persuasion transformation: lvl - {level}, keywords triggered - {keyword_match}",
                }
        
            return {
                "level": "low",
                "cues_detected": [],
                "ext": False,
                "response": "No signs of AI transformation detected.",
            }



        

        # Text pathway designed explicitly for text analysis that the user has entered.
        elif isinstance(n, str):
            text_lower = n.lower()   
            for level, words in certainty_words.items():

                if any(keyword in text_lower for keyword in words["keywords"]):

                    keyword_match = [word for word in words["keywords"] if word in text_lower]

                    print(f"Level initiated: {level}")
                    print(f"Matched cues: {keyword_match}")

                    return {
                        "level": level,
                        "cues_detected": keyword_match,
                        "is_text": True,
                        "response": f"The information entered shows signs of AI persuasion transformation: lvl - {level}, keywords triggered - {keyword_match}",
                    }
                
            return {
                "level": "low",
                "is_text": False,
                "response": "No signs of AI transformation detected.",
            }
      
        else:

            return {
                    "level": "low",
                    "is_text": False,
                    "response": "No signs of AI transformation detected.",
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


@app.route("/api/song")
def main():
    text = request.args.get("input")
    url = request.args.get("urlData")

    split_data = text.split() if text else []

    # Debug print.
    print(text)
    print(split_data)

    watch = Watch()

    # watch.structure(url) now returns a dictionary, so jsonify handles it cleanly
    if text and len(split_data) > 1:
        return jsonify(watch.structure(text))
    elif url:
        return jsonify(watch.structure(url))
    else:
        return jsonify({
            "error": "No valid input provided",
            "level": "none",
            "has_transformation": False,
            "response": "Error: Please check the formatting of the information provided.",
        }), 400



if __name__ == "__main__":
    app.run(debug=True)