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

        - Hallucinations:
            - None / Present
            - Short explanation

        - Strengths:
            - ...

        - Weaknesses:
            - ...

    Mandatory rules:
    - All sections must be present.
    - The "Strengths" and "Weaknesses" sections must each contain at least one item.
    - If no strength is identified, write:
    - No strength identified.
    - If no weakness is identified, write:
    - No weakness identified.
    - Do not add anything outside of this format.
"""

