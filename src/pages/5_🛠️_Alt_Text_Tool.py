import streamlit as st
import os
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import re
from scripts.connections import Endpoint
import time
from dotenv import load_dotenv

##############################
####     Mise en page     ####
##############################

st.set_page_config(
    layout="wide",
    page_title="TX xHighight",
    page_icon="📊"
    )

##### Définition Variables 
load_dotenv()
project_path = os.getenv("PROJECT_PATH")

@st.cache_data
def load_chunks():
    with open(project_path + "/data/Aura/data_for_indexation.json", encoding="utf-8") as f:
        return json.load(f)

chunks = load_chunks()

service_url = "https://devopsmgy6c2in77646-euw1-28dsw20729-aiai.3dx-staging.3ds.com"
mli_url = "https://euw1-mlistg-mlinference.3dx-staging.3ds.com"
tenant = "euw1"
username = "SVC_3DEXPERIENCE_KPI"
password = "SandboxesLovers06!"


##### Début Script 
st.session_state.url = st.text_input(label="Paste the image link")

if st.session_state.url:
    st.image(st.session_state.url)

    image_name = st.session_state.url.split('/')[-1]

    def get_chunk_order(chunk):
        event_id = chunk.get("event__id", "")
        
        match = re.search(r'\.htm(?:_(\d+))?$', event_id)

        if match:
            # .htm => chunk 1
            # .htm_2 => chunk 2
            return int(match.group(1)) if match.group(1) else 1
        
        # si format inattendu
        return float("inf")


    # retrouver la chunk contenant l'image
    chunk_image = [
        d for d in chunks 
        if st.session_state.url in d.get("content__body", "")
    ]

    content_title = chunk_image[0]["content__title"]
    content_description = chunk_image[0]["content__description"]
    url_doc = chunk_image[0]["event__id"]
    st.text(url_doc)

    if chunk_image:
        current_chunk = chunk_image[0]

        # récupérer l'identifiant du document sans le suffixe _n
        base_doc = re.sub(r'_?\d+$', '', current_chunk["event__id"])

        # garder uniquement les chunks du même document
        document_chunks = [
            c for c in chunks
            if re.sub(r'_?\d+$', '', c["event__id"]) == base_doc
        ]

        # trier les chunks du document
        document_chunks = sorted(document_chunks, key=get_chunk_order)

        # retrouver l'index de la chunk image
        current_index = document_chunks.index(current_chunk)

        # chunk précédente si elle existe
        previous_chunk = (
            document_chunks[current_index - 1]
            if current_index > 0
            else None
        )

        # chunk suivante si elle existe
        next_chunk = (
            document_chunks[current_index + 1]
            if current_index < len(document_chunks) - 1
            else None
        )

        content_before = previous_chunk["content__body"] if previous_chunk else ""
        content_current = current_chunk["content__body"]
        content_after = next_chunk["content__body"] if next_chunk else ""

    endpoint = Endpoint(service_url, tenant)

    CRAFT = f"""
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

    # ROLE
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
    - Limit to 1–2 sentences maximum.

    # TARGET
    Length: Between 80 and 150 characters.
    """

    gautier_context = f"""
    You are writing alt text for an image in a technical documentation page.

    Length: Between 80 and 150 characters.

    Image filename: {image_name} - ONLY for context, don't write it in the alt text

    Chunk immediately before the image:
    \"\"\"
    {content_before}
    \"\"\"

    Chunk that contains the image:
    \"\"\"
    {content_current}
    \"\"\"

    Chunk immediately after the image:
    \"\"\"
    {content_after}
    \"\"\"

    Alt text:
    """

    post_url = f"/api/v1/tools/media_extraction_open/submit?tool_namespace=ai-assistant-data-processing"

    parsers = [
        "mistralai/mistral-ocr",
        "nvidia/nemotron-parse",
    ]

    contexts = {
        "CRAFT Method": CRAFT,
        #"without_context": "",
    }

    figure_describer = [
        "mistralai/Mistral-Small-4-119B-2603",
        "mistralai/mistral-medium-3.5-128B",
    ]

    results = []

    total_iterations = len(parsers) * len(figure_describer) * len(contexts)
    current_iteration = 0

    with endpoint.run(username, password) as client:
        endpoint.make_get_request(client, f"/api/v1/tools")

        progress_bar = st.progress(0, text="Requesting...")
            
        for context_label, context_value in contexts.items():
            for fd in figure_describer:
                for parser_name in parsers:
                    payload = {
                        "params": {
                            "describe_pictures": True,
                            "classify_images": False,
                            "doc_parser_params": {
                                "parser_name": parser_name,
                                "image_placeholder": "<!image>",
                                "table_placeholder": "<!table>",
                            },
                            "figure_describer_params": {
                                "model_name" : fd,
                            },
                            "add_object_info": False,
                        },
                        "args": {
                            "dataframe_records": [
                                {
                                    "input": st.session_state.url,
                                    "type": "url",
                                    "format": st.session_state.url.split(".")[-1],
                                    "title": image_name,
                                    "image_context": context_value,
                                }
                            ]
                        },
                    }

                    try:
                        resp = endpoint.make_post_request(client, post_url, payload)
                        resp_json = resp.json()
                        results.append({
                            "context_condition": context_label,
                            "describer": fd,
                            "parser": parser_name,
                            "response": resp_json[0]["chunk_content"],
                        })
                    except Exception as e:
                        results.append({
                            "parser": parser_name,
                            "context_condition": context_label,
                            "describer": fd,
                            "status": "error",
                            "response": None,
                        })

                    current_iteration +=1
                    progress_bar.progress(
                        current_iteration / total_iterations,
                        text=f"Requesting... ({current_iteration}/{total_iterations})"
                    )
                    time.sleep(0.2)
    
    df = pd.DataFrame(results)
    df.to_csv("data.csv")

    #df = pd.read_csv("data.csv")
    def color_cells(val):
        if val == parsers[0]:
            return 'background-color: #04d449' 
        elif val == parsers[1]:
            return 'background-color: #8ea1f5'  
        elif val == list(contexts.keys())[0]:
            return 'background-color: #6e6d5d' 
        #elif val == list(contexts.keys())[1]:
        #    return 'background-color: #dbd812'  
        elif val == figure_describer[0]:
            return 'background-color: #de2b21'  
        elif val == figure_describer[1]:
            return 'background-color: #be8ef5'  

    styled_df = df.style.applymap(color_cells)

    st.table(styled_df)
    progress_bar.empty()
