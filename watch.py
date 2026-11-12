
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
        parsed_url = urlparse(n.strip())

        '''First look through data -> n for any url netloc/schemes before text. '''
        if parsed_url.scheme in ("http", "https") and parsed_url.netloc:

            # Extract the users URL if it is present.
            webpage_text = extract_webpage_text(n)


            # Extract the specific level and keywords that match whatever the user's input is.
            for level, words in certainty_words.items():
                keyword_match = [word for word in words["keywords"] if word in webpage_text]

                text = webpage_text
                
                keyword_string = " ".join(keyword_match)
                index_num = text.lower().find(keyword_string.lower()) # Return the Index number where the keyword is found e.g (index 50)


                # Find the index of the words and return the 100 words surrounding it.
                if index_num != -1:
                    # Find the max value from 0 then subtract 100 from it.
                    start = max(0, index_num - 100)
                    # Find the min value from the text length to the index value plus 100
                    end = min(len(text), index_num + len(keyword_match) + 100)
                    # slice in between these two values to grab the specific context/ keyword for the user.

                    context = text[start:end]
                    print(f"Context logged: -> {context}")

                if any(keyword in webpage_text for keyword in words["keywords"]): 

                    print(f"Keyword level triggered: {level}")
                    print(f"Matching keywords found within level {level}: -> {keyword_match}")


                    # If the level is low then return a json payload to the user with the context of the keyword and the location of the article.
                    if level == "low":
                        return {
                            "url_detected": parsed_url,
                            "level": level,
                            "keywords_detected": keyword_match,
                            "status": "Analysis Completed.",
                            "context": f"Context detected around keywords: {keyword_match}: -> {context}",
                            "location": f" Article published by: {parsed_url.netloc}",
                            "response": f"The information entered shows signs of potential certainty language: lvl detected - {level}, keywords triggered - {keyword_match}",
                        }
                    
                    # IF the level is mid or high then return a the same json payload to the user to extract the main contents from it.
                    if level == "mid" or level == "high":
                        return {
                        "url_detected": parsed_url,
                        "level": level,
                        "keywords": keyword_match,
                        "status": "Analysis Completed",
                        "context": f"Context detected around keywords: {keyword_match}: -> {context}",
                        "location": f" Article published by: {parsed_url.netloc}",                                                                 # New line addition.
                        "response": f"The text contains the certainty word: {keyword_match}, lvl inferred - {level}, further analysis is recommended." + "\n" +
                         "This alone isn't a valid sign of certainty language ",
                }



                
        
            return {
                "level": "low",
                "keywords": [],
                "text": False,
                "response": "No signs of AI transformation detected.",
            }



        


        # If no URL go down the text pathway while making sure n's data type is a str.
        elif isinstance(n, str):
            text_lower = n.lower()   
            for level, key_words in certainty_words.items():

                if any(keyword in text_lower for keyword in key_words["keywords"]):

                    keyword_match = [word for word in key_words["keywords"] if word in text_lower ]

                    print(f"Level initiated: {level} Keyword detected: {keyword_match}")

                    if len(keyword_match) > 1:

                        return {
                            "level": level,
                            "keywords": keyword_match,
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
        #  Small architectural decision made to always start with the wrong data type before moving into returning the right data type.
        if not n or not isinstance(n, str) or not n.strip():
            return {
                "error": "No input string provided",
                "level": "none",
                "has_transformation": False,
                "response": "Error: Empty text payload",
            }
    
        return self.analysis(n)
    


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
