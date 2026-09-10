import requests
import base64
from urllib.parse import urlparse
import os

prompt_alt_text_non_modifiable = """
    # CONTEXT
    This image is inserted in a software user's guide. 
    \"\"\"
    Guide title : {content_title}
    \"\"\"
    Guide description : {content_description}
    \"\"\"
    Image filename: {image_name}
    \"\"\"
    Chunk of the guide immediately before the image:
    \"\"\"
    {content_before}
    \"\"\"
    Chunk of the guide that contains the image:
    \"\"\"
    {content_current}
    \"\"\"
    Chunk of the guide immediately after the image:
    \"\"\"
    {content_after}
    \"\"\"
    The alternative text must be readable by a screen reader.
    {prompt_alt_text}
"""

prompt_alt_text_modifiable = """# ROLE
    You are a technical writer specializing in accessibility documentation.

    # ACTION
    Create alternative text for the uploaded image, following these guidelines:

    ## Start
    - Begin with the most important information first, so screen reader users hear the key point immediately.
    - Open with the image type:
    - "A screenshot presents..."
    - "A diagram illustrates..."
    - "A graph shows..."

    ## Content
    - Describe only what is relevant to the reader's understanding — keep it focused and purposeful.
    - Emphasize the *purpose* of the image rather than listing every visible element.

    ## Wording
    - Integrate keywords naturally to support SEO, without sounding forced.
    - Do not use words like "image" or "photo" — screen readers already announce this.
    - Match the tone and terminology of the surrounding page content for accuracy and coherence.

    # FORMAT

    ## Length
    - Keep the description short and scannable:
    - **Simple screenshots**: 10–30 words
    - **Annotated screenshots** (numbers, leader lines, added text): 20–50 words
    - **Complex diagrams**: 20–40 words
    - Limit to 1 sentence maximum.
"""

prompt_llm_as_a_judge_non_modifiable ="""
    The image is inserted between two parts of the documentation.
    The chunks of data serves only to understand the role of the image in the documentation.

    Chunk of data containing the media: 
    {content_current}

    Chunk of data before the one containing the media: 
    {content_before}

    Chunk of data after the one containing the media: 
    {content_after}

    Generated alt text:
    {alt_text}

    {prompt_llm_as_a_judge}
"""

prompt_llm_as_a_judge_modifiable = """Your task:
    Evaluate whether the alt text is appropriate for the documentation context.

    Do not rewrite the alt text. Do not propose a new alt text.
    Analyze only the alt text provided.

    ### Here the context is given with the media, the text of the chunk containing documentation, the one before and the one after and also with the alt text generated

    Respond STRICTLY in this format:
        - Documentary relevance score: X/2 with brief explanation of the score
            - 0: The alt text describes something other than the image or is incompatible with the documentation context.

            - 1: The alt text correctly describes the image but is missing at least one important functional element OR uses imprecise terminology.

            - 2:
                - The alt text correctly describes the image,
                - uses the terminology present in the documentation,
                - contains no missing important information,
                - contains no hallucinations.

        - Hallucinations: None / Present (Short explanation if needed)

        - Strengths:
            - ...

        - Weaknesses:
            - ...

    # REQUIRED OUTPUT

    Respond STRICTLY and ONLY with the following structure:

    Documentary relevance score: X/2 with brief explanation of the score
    0: The alt text describes something other than the image or is incompatible with the documentation context.
    1: The alt text correctly describes the image but is missing at least one important functional element OR uses imprecise terminology.
    2: The alt text correctly describes the image, uses the terminology present in the documentation, contains no missing important information, and contains no hallucinations.
    Hallucinations: None / Present (Short explanation if needed)
    Strengths:
    At least one specific strength of the alt text.
    Weaknesses:
    At least one specific weakness of the alt text.

    IMPORTANT:
    Your response MUST start exactly with:
    "- Documentary relevance score:"

    Your response MUST contain exactly these four sections:

    Documentary relevance score
    Hallucinations
    Strengths
    Weaknesses

    Do not output any other text.
"""

def get_token():
    url = "https://euw1-mlistg-mlinference.3dx-staging.3ds.com/auth/token"
    username = "SVC_3DEXPERIENCE_KPI"
    password = "SandboxesLovers06!"

    response = requests.get(
        url,
        headers={"accept": "application/json"},
        auth=(username, password),
    )

    if response.status_code == 200:
        data = response.json()
        return data["access_token"]
    else:
        return None

def url_to_local_base64(url, base_path=r"\\dsone\rnd\R428rel\BSFDOCEN\win_b64.doc\English"):
    # Parse l'URL et récupère le chemin
    parsed = urlparse(url)
    path_parts = [p for p in parsed.path.split("/") if p]  # enlève les segments vides

    if len(path_parts) < 2:
        raise ValueError(f"L'URL ne contient pas assez de segments : {path_parts}")

    # Prend les 2 derniers éléments
    last_two = path_parts[-2:]

    # Construit le chemin local complet
    local_path = os.path.join(base_path, *last_two)

    if not os.path.exists(local_path):
        raise FileNotFoundError(f"Fichier introuvable : {local_path}")

    with open(local_path, "rb") as f:
        image_base64 = base64.b64encode(f.read()).decode("utf-8")

    return image_base64

def get_llm_as_a_judge(url, format, prompt):
    token = get_token()

    headers = {
        "accept": "application/json",
        "Authorization": "Bearer " + token,
    }

    image_base64 = url_to_local_base64(url)

    url_API = 'https://euw1-mlistg-mlinference.3dx-staging.3ds.com/api/mli/v1/chat/completions'
    # Définir la payload complète directement
    payload_describer = {
       "model": "mistralai/Mistral-Small-4-119B-2603",
        "max_tokens":500,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Describe only the elements in the image that can be objectively observed. Do not provide any alt text, and do not try to be fancy."},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/{format};base64,{image_base64}"}
                        }
                    ]
                }
            ]
    }

    response = requests.post(url_API, headers=headers, json=payload_describer, timeout=60)

    description = response.json()["choices"][0]["message"]["content"]

    description_prompt = f"""
    Description of the picture :
    {description}
    """ 

    payload_llm_as_a_judge = {
           "model": "openai/gpt-oss-120b",
            "max_tokens":300,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": f"{description_prompt} + {prompt}"},
                        ]
                    }
                ]
        }
    llm_as_a_judge = requests.post(url_API, headers=headers, json=payload_llm_as_a_judge, timeout=60)
    llm_as_a_judge = llm_as_a_judge.json()
    
    return llm_as_a_judge["choices"][0]["message"]["content"]

if __name__ == "__main__":
    print(get_llm_as_a_judge("https://help.3ds.com/2026x/english/DSDoc/VpeUserImages/ov-VPE-AppDescription.png", "png", prompt_llm_as_a_judge_non_modifiable+ prompt_llm_as_a_judge_modifiable))