import os
import time
import logging
import argparse
import numpy as np
import pandas as pd
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import List

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- 1. NLP Semantic matching tools ---

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """Calculate the cosine similarity between two vectors."""
    dot_product = np.dot(v1, v2)
    norm_v1 = np.linalg.norm(v1)
    norm_v2 = np.linalg.norm(v2)
    return dot_product / (norm_v1 * norm_v2)

class TagRegistry:
    """Vector Database with LLM-in-the-loop Semantic Verification"""
    def __init__(self, client: genai.Client, threshold: float = 0.85):
        self.client = client
        self.threshold = threshold
        self.registry = {} # Maps canonical tag string -> its vector embedding

    def get_embedding(self, text: str) -> List[float]:
        max_retries = 5
        for attempt in range(max_retries):
            try:
                response = self.client.models.embed_content(
                    model='gemini-embedding-001',
                    contents=text,
                )
                return response.embeddings[0].values
            except Exception as e:
                if attempt == max_retries - 1:
                    logging.error(f"    [!] Failed to get embedding for '{text}' after {max_retries} attempts. Error: {e}")
                    return None
                wait_time = (2 ** attempt) + 2  # 3s, 4s, 6s, 10s...
                logging.warning(f"    [~] API Error on embedding. Retrying in {wait_time}s...")
                time.sleep(wait_time)

    def _verify_merge_with_llm(self, tag1: str, tag2: str) -> bool:
        """DYNAMIC CROSS-ENCODER: Asks the LLM if two highly similar tags are actually the same."""
        prompt = f"""
        You are an ontology manager for a data archive.
        Are the tags '{tag1}' and '{tag2}' synonyms that refer to the EXACT same concept?
        Or are they distinct/opposite concepts (like rural vs urban, male vs female, import vs export)?

        Answer ONLY with the word YES (if they should be merged) or NO (if they are distinct).
        """
        try:
            response = self.client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.0)
            )
            answer = response.text.strip().upper()
            return "YES" in answer
        except Exception as e:
            logging.error(f"     [!] LLM Judge failed: {e}")
            return False # Default to safe (don't merge) if API fails

    def normalize_tag(self, raw_tag: str) -> str:
        """Takes a raw tag, finds if it semantically matches an existing one, or adds it."""
        raw_tag = raw_tag.lower().strip().replace(" ", "_")
        if not raw_tag: return None

        new_embedding = self.get_embedding(raw_tag)
        if new_embedding is None:
            return raw_tag # Fallback to raw tag if API permanently fails

        best_match = None
        highest_score = -1.0

        # Step 1: Bi-Encoder (Fast Vector Search)
        for existing_tag, existing_embedding in self.registry.items():
            score = cosine_similarity(new_embedding, existing_embedding)
            if score > highest_score:
                highest_score = score
                best_match = existing_tag

        # Step 2: Cross-Encoder (LLM Verification)
        if best_match and highest_score >= self.threshold:
            # Auto-merge if practically identical
            if highest_score >= 0.98:
                logging.info(f"     [NLP] Auto-Resolved '{raw_tag}' -> '{best_match}' (Score: {highest_score:.2f})")
                return best_match

            # If fuzzy, ask the LLM Judge to verify logic!
            logging.info(f"     [NLP] Candidate Match: '{raw_tag}' & '{best_match}' (Score: {highest_score:.2f}). Asking LLM Judge...")
            is_valid_merge = self._verify_merge_with_llm(raw_tag, best_match)

            if is_valid_merge:
                logging.info(f"     [NLP] ↳ Judge Approved Merge -> '{best_match}'")
                return best_match
            else:
                logging.info(f"     [NLP] ↳ Judge Rejected Merge (Opposites/Distinct). Keeping '{raw_tag}'")
                self.registry[raw_tag] = new_embedding
                return raw_tag

        else:
            logging.info(f"     [NLP] Registered NEW tag: '{raw_tag}' (Best match was only {highest_score:.2f})")
            self.registry[raw_tag] = new_embedding
            return raw_tag


# --- 2. Gemini Extraction Schema (with Sinkhole) ---

class ArchivalRecord(BaseModel):
    title: str = Field(description="Format: '[Primary Subject] - [Location] - [Year]'. Delimit strictly with hyphens. No chart types.")
    description: str = Field(description="Must start directly with 'Presents '. Strictly objective data description. No adjectives, no chart types.")
    visual_format: str = Field(description="SINKHOLE: Extract any mention of chart types (e.g., Pie Chart, Map, Bar Chart, Pictogram) into this field to keep them out of the archive metadata.")
    archival_tags: List[str] = Field(description="High-level faceted tags (geo:, time:, topic:). Map specific terms up to parent categories (e.g. topic:demographics).")


# --- 3. Main Processing Logic with Few-Shot Prompting ---

def process_row(client: genai.Client, row: pd.Series) -> ArchivalRecord:
    prompt = f"""
    You are an expert data archivist. Standardize the metadata.

    RULES:
    1. Isolate the visual format (e.g., Pie Chart, Map) into 'visual_format' so it is completely stripped from the title, description, and tags.
    2. Description must start with "Presents " and be perfectly objective. Remove interpretive adjectives.
    3. For 'archival_tags', you MUST include BOTH the broad macro-category (e.g., `topic:demographics`, `topic:economy`) AND the highly specific granular topics (e.g., `topic:sex_ratio`, `topic:literacy`, `topic:rural_population`, `topic:fertility`). Do NOT erase specific details!
    4. Exclude generic junk words (data, comparison, percentage) and chart types from tags.

    --- EXAMPLE 1 ---
    Input Title: Gujarat District Data Pie Chart
    Input Description: A pie chart displaying percentage data across various districts of Gujarat, India. Highlights Kutch with a significant 23% share.
    Input Tags: Gujarat; pie chart; percentage data; districts

    Output:
    {{
      "title": "District Data - Gujarat",
      "description": "Presents percentage distributions across the districts of Gujarat, India, with specific data points for Kutch.",
      "visual_format": "Pie Chart",
      "archival_tags": ["geo:india", "geo:gujarat", "geo:districts"]
    }}

    --- EXAMPLE 2 ---
    Input Title: Percentage of Rural and Urban Population in Himachal Pradesh - 1981
    Input Description: Presents a stacked bar chart showing the percentage of rural and urban populations in the districts of Himachal Pradesh in 1981, indicating a predominantly rural demographic.
    Input Tags: Himachal Pradesh; rural population; demographics; comparison

    Output:
    {{
      "title": "Rural and Urban Population - Himachal Pradesh - 1981",
      "description": "Presents the distribution of rural and urban populations across the districts of Himachal Pradesh in 1981.",
      "visual_format": "Stacked Bar Chart",
      "archival_tags": ["geo:india", "geo:himachal_pradesh", "time:1981", "topic:demographics", "topic:rural_population", "topic:urban_population"]
    }}

    --- EXAMPLE 3 ---
    Input Title: Sex Ratio by Age Groups - 1981
    Input Description: Shows the sex ratio by age groups in 1981, with male and female populations in thousands across different age brackets.
    Input Tags: topic:demographics; time:1981

    Output:
    {{
      "title": "Sex Ratio by Age Groups - 1981",
      "description": "Presents the sex ratio segmented by age groups in 1981, detailing male and female populations across brackets.",
      "visual_format": "Pyramid Chart",
      "archival_tags": ["time:1981", "topic:demographics", "topic:sex_ratio", "topic:age_structure"]
    }}

    --- REAL DATA TO PROCESS ---
    Input Title: {row.get('title', '')}
    Input Description: {row.get('description', '')}
    Input Tags: {row.get('tags', '')}
    Output:
    """

    max_retries = 5
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=ArchivalRecord,
                    temperature=0.0 # Strict compliance
                )
            )
            return response.parsed
        except Exception as e:
            if attempt == max_retries - 1:
                logging.error(f"Gemini generation error: {e}")
                return None
            wait_time = (2 ** attempt) + 2
            logging.warning(f"API Error on text generation. Retrying in {wait_time}s...")
            time.sleep(wait_time)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="metadata.csv", help="Input CSV file")
    parser.add_argument("--output", default="cleaned_metadata.csv", help="Output CSV file")
    parser.add_argument("--threshold", type=float, default=0.85, help="Cosine similarity threshold for tag candidate matching")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        logging.error("GEMINI_API_KEY not found in environment variables.")
        return

    client = genai.Client(api_key=api_key)
    tag_registry = TagRegistry(client, threshold=args.threshold)

    try:
        df = pd.read_csv(args.input)
    except FileNotFoundError:
        logging.error(f"Input file not found: {args.input}")
        return

    # --- RESUMPTION LOGIC ---
    start_index = 0
    output_exists = os.path.exists(args.output)

    if output_exists:
        try:
            processed_df = pd.read_csv(args.output)
            start_index = len(processed_df)
            logging.info(f"Found existing output file. Resuming from row {start_index}...")

            # Rehydrate the tag registry to maintain consistency
            logging.info("Rebuilding tag vector registry from previously processed rows...")
            for existing_tags in processed_df['tags'].dropna():
                for tag in existing_tags.split('; '):
                    if tag and tag not in tag_registry.registry:
                        # Fetch embeddings for already established tags
                        embedding = tag_registry.get_embedding(tag)
                        if embedding is not None:
                            tag_registry.registry[tag] = embedding

        except Exception as e:
            logging.warning(f"Could not read existing output file to resume: {e}")

    for index, row in df.iloc[start_index:].iterrows():
        logging.info(f"Processing row {index}: {row.get('title', 'Unknown')}")

        extracted_data = process_row(client, row)

        if extracted_data:
            # Normalize and deduplicate tags
            normalized_tags = []

            # Hard blocklist just as an extra safety net against common junk
            forbidden_substrings = ['pie_chart', 'bar_chart', 'line_chart', 'map', 'pictogram', 'choropleth', 'illustration', 'percentage', 'comparison', 'data', 'statistics', 'graph']

            for raw_tag in extracted_data.archival_tags:
                if any(bad_word in raw_tag.lower() for bad_word in forbidden_substrings):
                    continue

                canon_tag = tag_registry.normalize_tag(raw_tag)
                if canon_tag and canon_tag not in normalized_tags:
                    normalized_tags.append(canon_tag)

            # Update dataframe row
            df.at[index, 'title'] = extracted_data.title
            df.at[index, 'description'] = extracted_data.description
            df.at[index, 'tags'] = "; ".join(normalized_tags)

            # Write incrementally
            row_df = pd.DataFrame([df.iloc[index]])
            row_df.to_csv(args.output, mode='a', header=not output_exists, index=False)
            output_exists = True

        time.sleep(0.5) # Rate limit padding

    logging.info(f"Finished. Final Tag Ontology contains {len(tag_registry.registry)} unique concepts.")

if __name__ == "__main__":
    main()