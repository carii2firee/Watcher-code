
from flask import Flask, jsonify, request

app = Flask(__name__)


class TEXTWATCH:

    def analysis(self, n):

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

     
        if isinstance(n, str) and n.strip():
            analyzed_text = n

            # Both text and extracted URL content now share this pathway.
            text_lower = analyzed_text.lower()

            for level, words in certainty_words.items():

                keyword_match = [
                    word for word in words["keywords"]
                    if word.lower() in text_lower
                ]
                
                print(f"Keyword matched data: {keyword_match}")

                # Continue to the next category if no keywords match.
                if not keyword_match:
                    continue

                print(f"Level recovered: {level}")
                print(f"Matching keywords: {keyword_match}")


            # Require more than one matching keyword for a stronger
            # preliminary signal, regardless of input type.
            if len(keyword_match) > 1:

                result = {
                    "level": level,
                    "keywords_detected": keyword_match,
                    "status": "Analysis Completed",
                    "response": (
                        f"The submitted information contains "
                        f"certainty language. Level: {level}. "
                        f"Keywords identified: {keyword_match}"
                    ),
                }

                return result

            else:
                return {
                    "level": "low",
                    "matched_level": level,
                    "keywords_detected": keyword_match,
                    "status": "Insufficient Evidence",
                    "response": (
                        "Too little evidence was found to provide "
                        "a proper analysis."
                    ),
                }

        # Reached only when no keywords matched any category.
        return {
            "level": "low",
            "keywords_detected": [],
            "status": "Analysis Completed",
            "text": False,
            "response": "error: The submitted information could not be analyzed.",
        }

    def text_structure(self, n):

        if not isinstance(n, str) or not n.strip():

            return {
                "error": "No input string provided",
                "level": "none",
                "has_transformation": False,
                "response": "Error: Empty text payload.",
            }

        return self.analysis(n)


@app.route("/api/text", methods=["POST"])
def main():

    data = request.get_json(silent=True) or {}
    user_input = data.get("text")

    watch = TEXTWATCH()
    watcher_response = watch.text_structure(user_input)

    if "error" in watcher_response:
        return jsonify(watcher_response), 400

    return jsonify(watcher_response)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
