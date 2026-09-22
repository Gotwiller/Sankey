import streamlit as st
import os
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import re
from scripts.connections import Endpoint
import time
from dotenv import load_dotenv
from scripts import prompts_API as p
import requests
import base64

##############################
####     Mise en page     ####
##############################
hide_streamlit_style = """
                <style>
                div[data-testid="stToolbar"] {
                visibility: hidden;
                height: 0%;
                position: fixed;
                }
                div[data-testid="stDecoration"] {
                visibility: hidden;
                height: 0%;
                position: fixed;
                }
                div[data-testid="stStatusWidget"] {
                visibility: hidden;
                height: 0%;
                position: fixed;
                }
                #MainMenu {
                visibility: hidden;
                height: 0%;
                }
                header {
                visibility: hidden;
                height: 0%;
                }
                footer {
                visibility: hidden;
                height: 0%;
                }
                </style>
                """
st.markdown(hide_streamlit_style, unsafe_allow_html=True) 

st.set_page_config(
    layout="wide",
    page_title="TX xHighight",
    page_icon="📊"
    )

##### Définition Variables 
load_dotenv()
project_path = os.getenv("PROJECT_PATH")

# --- Erreur #1 : variable d'environnement manquante ---
if not project_path:
    st.error("The PROJECT_PATH environment variable was not found. Please check your .env file.")
    st.stop()
 
@st.cache_data
def load_chunks():
   # --- Erreur #2 : fichier JSON absent, mal formé ou vide ---
    file_path = project_path + "/data/Aura/data_for_indexation.json"
    try:
        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        st.error(f"File not found: {file_path}")
        st.stop()
    except json.JSONDecodeError as e:
        st.error(f"The JSON file is malformed: {e}")
        st.stop()
 
    if not data:
        st.error("The chunks file is empty.")
        st.stop()
 
    return data
 
chunks = load_chunks()

service_url = "https://devopsmgy6c2in2164627-euw1-29dsw10917-aiai.3dx-staging.3ds.com/"
mli_url = "https://euw1-mlistg-mlinference.3dx-staging.3ds.com"
tenant = "euw1"
username = "SVC_3DEXPERIENCE_KPI"
password = "SandboxesLovers06!"

colG, colD = st.columns(2)
##### Début Script 
st.session_state.url = colG.text_input(label="Paste the image link")

if st.session_state.url:
    st.session_state.url = re.sub(
        r"english", "English", st.session_state.url, flags=re.IGNORECASE
    )

st.session_state.format_image = st.session_state.url.split(".")[-1]

st.session_state.prompt_alt_text = colD.text_area(label="Edit the prompt for alt text generation (Context is providen automatically to the LLM)", 
    value =p.prompt_alt_text_modifiable, height="stretch")

st.session_state.prompt_llm_as_a_judge = colD.text_area(label="Edit the prompt for llm as a judge evaluation (Context is providen automatically to the LLM)", value= p.prompt_llm_as_a_judge_modifiable, height="stretch")

if st.session_state.url:
    colG.image(st.session_state.url)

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


    # --- Erreur #4 : IndexError si aucune chunk ne contient l'URL ---
    if not chunk_image:
        st.error("No chunk matching this image URL was found in the data.")
        st.stop()

    try:
        content_title = chunk_image[0]["content__title"]
        content_description = chunk_image[0]["content__description"]
        url_doc = chunk_image[0]["event__id"].split("htm_")[0] + "htm"
    except KeyError as e:
        st.error(f"Missing key in the matching chunk: {e}")
        st.stop()

    colG.text("Link(s) to the documentation in which the image appears :")
    colG.caption(url_doc)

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

    try:
        endpoint = Endpoint(service_url, tenant)
    except Exception as e:
        st.error(f"Could not initialize the connection to the endpoint: {e}")
        st.stop()

    CRAFT = p.prompt_alt_text_non_modifiable.format(
        content_title=content_title,
        content_description=content_description,
        image_name=image_name,
        content_before=content_before,
        content_current=content_current,
        content_after=content_after,
        prompt_alt_text=st.session_state.prompt_alt_text
    ) 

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

    def extract_description(text, field_name):
        pattern = rf"\*{{0,2}}{field_name}\*{{0,2}}:\s*\*{{0,2}}(.*?)\*{{0,2}}(?=\n?\*{{0,2}}[A-Z][a-zA-Z]*:\s|\Z)"
        match = re.search(pattern, text, re.DOTALL)
        if not match:
            return None
        result = match.group(1).strip()
        # nettoyage final au cas où des ** trainent encore (markdown imbriqué, etc.)
        result = re.sub(r'\*{1,2}', '', result).strip()
        return result

    with colG:
        colGG, colGD = st.columns(2)

        #####Bouton Generation ALt Text
        with colGG:
            st.session_state.alt_text_button = st.button("Generate Alt Text", use_container_width=True)

        #####Bouton Generation ALt Text + LLM as a judge
        with colGD:
            st.session_state.alt_text_llm_button = st.button("Generate Alt Text and LLM as a judge",  use_container_width=True)

    if st.session_state.alt_text_button:
        total_iterations = len(parsers) * len(figure_describer) * len(contexts)

    elif st.session_state.alt_text_llm_button:
        total_iterations = len(parsers) * len(figure_describer) * len(contexts) * 2

    current_iteration = 0

    if st.session_state.alt_text_button is True or st.session_state.alt_text_llm_button is True:
        try:
            with endpoint.run(username, password) as client:
                try:
                    endpoint.make_get_request(client, f"/api/v1/tools")
                except Exception as e:
                    st.error(f"Initial GET request to /api/v1/tools failed: {e}")
                    st.stop()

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
                                            "format": st.session_state.format_image,
                                            "title": image_name,
                                            "image_context": context_value,
                                        }
                                    ]
                                },
                            }

                            try:
                                resp = endpoint.make_post_request(client, post_url, payload)
                                resp_json = resp.json()

                                # --- Erreur #6 : réponse vide ou clé chunk_content absente ---
                                if not resp_json:
                                    raise ValueError("Empty response from the API")
                                if "chunk_content" not in resp_json[0]:
                                    raise KeyError("Missing 'chunk_content' key in the response")
                                
                                results.append({
                                    "describer": fd,
                                    "parser": parser_name,
                                    "response": extract_description(resp_json[0]["chunk_content"], "Description"),
                                    "llm_as_a_judge" : "WIP",
                                })
                            except Exception as e:
                                results.append({
                                    "parser": parser_name,
                                    "describer": fd,
                                    "status": "error",
                                    "response": None,
                                    "llm_as_a_judge" : "Not requested",
                                })

                            current_iteration +=1
                            progress_bar.progress(
                                current_iteration / total_iterations,
                                text=f"Requesting... ({current_iteration}/{total_iterations})"
                            )
        
        except Exception as e:
            st.error(f"Error while connecting or running the API requests: {e}")
            st.stop()

        df = pd.DataFrame(results)

        if st.session_state.alt_text_llm_button is True:
            judge_results = []

            for idx, row in df.iterrows():

                alt_text = str(row["response"])

                if not alt_text or alt_text == "None":
                    judge_results.append("N/A")
                    continue

                prompt_llm_as_a_judge = p.prompt_llm_as_a_judge_non_modifiable.format(
                    content_current=content_current,
                    content_before=content_before,
                    content_after=content_after,
                    alt_text=alt_text,
                    prompt_llm_as_a_judge=st.session_state.prompt_llm_as_a_judge
                )

                try:
                    resp_llm = p.get_llm_as_a_judge(
                        st.session_state.url,
                        st.session_state.format_image,
                        prompt_llm_as_a_judge
                    )

                    judge_results.append(resp_llm)

                except Exception as e:
                    judge_results.append(f"Error: {e}")

                current_iteration +=1
                progress_bar.progress(
                    current_iteration / total_iterations,
                    text=f"Requesting... ({current_iteration}/{total_iterations})"
                )

            df["llm_as_a_judge"] = judge_results
        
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

        # --- Erreur #8 : applymap déprécié + dataframe potentiellement vide ---
        if df.empty:
            st.warning("No results to display.")
        else:
            try:
                styled_df = df.style.map(color_cells)
            except AttributeError:
                styled_df = df.style.applymap(color_cells)
    
            st.table(styled_df)

        progress_bar.empty()
