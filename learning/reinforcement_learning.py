import os

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from openai import AzureOpenAI
import psycopg2

def call_ai(messages, temperature=0.0, top_p=1.0, max_completion_tokens=1000, print_ai_call_price=True) -> str:
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
    subscription_key = os.environ.get("AZURE_OPENAI_API_KEY_GPT4_1_NANO")
    model_name = "gpt-4.1-nano"
    api_version = "2024-12-01-preview"

    client = AzureOpenAI(
        api_version=api_version,
        azure_endpoint=endpoint,
        api_key=subscription_key,
    )

    response = client.chat.completions.create(
        messages=messages,
        max_completion_tokens=max_completion_tokens,
        temperature=temperature,
        top_p=top_p,
        seed=0,
        frequency_penalty=0.0,
        presence_penalty=0.0,
        model=model_name
    )

    if print_ai_call_price:
        prompt_cost = (response.usage.prompt_tokens / 1_000_000) * 0.1
        completion_cost = (response.usage.completion_tokens / 1_000_000) * 0.4
        cached_cost = (response.usage.prompt_tokens_details.cached_tokens / 1_000_000) * 0.03
        total_cost = prompt_cost + completion_cost + cached_cost
        print(f"Prompt cost: {total_cost:.6f} USD")

    return response.choices[0].message.content


def calculate_cosine_similarity(desired_output, ai_output):
    vect = TfidfVectorizer().fit([desired_output, ai_output])
    tfidf = vect.transform([desired_output, ai_output])
    return cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]


def insert_prompt_to_db(cur, conn, cosine_similarity, prompt, ideal_input, prompt_output):
    cur.execute(
        """
        INSERT INTO prompts (prompt_cosine_similarity, prompt, ideal_input, prompt_output)
        VALUES (%s, %s, %s, %s)
        """,
        (float(cosine_similarity), prompt, ideal_input, prompt_output)
    )
    conn.commit()


def get_db_connection():
    # FIXME move this into EVN variables or config file
    conn = psycopg2.connect(
        dbname="rl_db",
        user="rl_user",
        password="rl_password",
        host="localhost",
        port=5432
    )
    cur = conn.cursor()
    return conn, cur


def main():
    import sys
    print("**** Input text ****")
    with open("learning/data/input.txt", "r", encoding="utf-8") as f:
        input_data = f.read()
    print(input_data)
    print("*******************************")

    print("**** Ideal output text ****")
    with open("learning/data/ideal-output.txt", "r", encoding="utf-8") as f:
        ideal_output_data = f.read()
    print(ideal_output_data)
    print("*******************************")

    # Create DB connection and cursor once using new function
    try:
        conn, cur = get_db_connection()
    except Exception as e:
        import traceback
        traceback.print_exc()
        sys.exit(1)
    if not conn or not cur:
        sys.exit(1)

    prompt_history = []
    max_score = 0.0

    try:
        while True:
            print("Trying to improve the prompt... It's iteration number:", len(prompt_history) + 1)

            prompt_start = (
                "You are an expert in prompt engineering. "
                "Your task is create a new prompt for text removal. "
                "It has to remove all information identifying the hospital or patient. "
                "Return only a concrete prompt, do not start with any comment, description, or meta-information. "
                "Start the prompt directly with the text that I can use as a 'system' role message. "
                "Example of input data (starts with <input> element and ends with </input> element):\n"
                "<input>\n"
                f"{input_data}\n"
                "</input>\n"
                "Ideal output for that example (starts with <desired_output> element and ends with </desired_output> element):\n"
                "<desired_output>\n"
                f"{ideal_output_data}\n"
                "</desired_output>\n"
                "The new prompt cannot contain any references to the example input or output because it will be applied to different data. "
            )

            if len(prompt_history) < 10:
                prompt_improvement_messages = [
                    {
                        "role": "system",
                        "content": prompt_start
                    }
                ]
            else:
                sorted_history = sorted(prompt_history, key=lambda x: x["cosine_similarity"], reverse=True)
                top_5 = sorted_history[:5]
                bottom_5 = sorted_history[-5:] if len(sorted_history) >= 5 else sorted_history[-len(sorted_history):]

                prompt_improvement_messages = [
                    {
                        "role": "system",
                        "content": (
                                prompt_start +
                                "```"
                                "What is more there are some your good and bad previous prompts with their scores. "
                                "Score has values from 0 (the worse) to 1 (the best). So 1 is a perfect match with the ideal output. "
                                "Use them to create a new improved prompt. "
                        )
                    }
                ]
                for item in sorted(bottom_5, key=lambda x: x['cosine_similarity']):
                    prompt_improvement_messages.append({
                        "role": "user",
                        "content": f"Your bad previous prompt:\n"
                                   f"- prompt cosine_similarity={item['cosine_similarity']:.3f})\n"
                                   f"- prompt text:\n"
                                   f"```\n"
                                   f"{item['prompt']}\n"
                                   f"````\n"
                    })
                for item in sorted(top_5, key=lambda x: x['cosine_similarity']):
                    prompt_improvement_messages.append({
                        "role": "user",
                        "content": f"Your good previous prompt:\n"
                                   f"- prompt cosine_similarity={item['cosine_similarity']:.3f})\n"
                                   f"- prompt text:\n"
                                   f"```\n"
                                   f"{item['prompt']}\n"
                                   f"````\n"
                    })

            generated_prompt = call_ai(prompt_improvement_messages, temperature=0.8)

            messages = [
                {
                    "role": "system",
                    "content": generated_prompt
                },
                {
                    "role": "user",
                    "content": "Here is the input text for your task:\n"
                               "<input>\n"
                               f"{input_data}\n"
                               "</input>\n"
                }
            ]

            ai_output = call_ai(messages, temperature=0.0)
            score = calculate_cosine_similarity(ideal_output_data, ai_output)
            insert_prompt_to_db(cur, conn, score, generated_prompt, ideal_output_data, ai_output)

            prompt_history.append({
                "prompt": generated_prompt,
                "cosine_similarity": score
            })
    except Exception as e:
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    main()
