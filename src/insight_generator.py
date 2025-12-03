import google.generativeai as genai
import os
from pydantic import BaseModel, Field
from typing import List

# Define Structured Output Models
class PaperInsight(BaseModel):
    background: str = Field(description="Background and context of the study")
    methods: str = Field(description="Methodology used in the study")
    results: str = Field(description="Key results and findings")
    conclusions: str = Field(description="Conclusions drawn by the authors")
    key_findings: List[str] = Field(description="3-5 bullet points of the most critical findings")
    methodology_score: int = Field(description="Rating 1-10 of methodology rigor")
    methodology_critique: str = Field(description="Brief explanation of the score")

class ComparisonInsight(BaseModel):
    title: str = Field(description="Title for the comparison")
    hypothesis: str = Field(description="Common hypothesis or theme")
    methodology: str = Field(description="Comparison of methodologies")
    tabular_data: str = Field(description="Markdown table comparing quantitative data")
    conclusion: str = Field(description="Synthesis conclusion")
    key_findings: List[str] = Field(description="List of key comparative findings")

def generate_paper_insight(text: str) -> PaperInsight:
    """Generates structured insight for a single paper."""
    model = genai.GenerativeModel("gemini-flash-latest")
    prompt = f"""
    Analyze the following scientific text and extract the key information into the specified structure.
    
    Text:
    {text[:30000]} # Truncate to avoid token limits if necessary
    """
    
    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=PaperInsight
            )
        )
        return PaperInsight.model_validate_json(response.text)
    except Exception as e:
        print(f"Error generating paper insight: {e}")
        return PaperInsight(
            background="Error", methods="Error", results="Error", conclusions="Error",
            key_findings=[], methodology_score=0, methodology_critique="Error"
        )

def generate_comparison_insight(papers_text: str) -> ComparisonInsight:
    """Generates comparative insight for multiple papers."""
    model = genai.GenerativeModel("gemini-flash-latest")
    prompt = f"""
    Compare the following scientific papers and provide a structured synthesis.
    
    Papers Content:
    {papers_text[:50000]}
    """
    
    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=ComparisonInsight,
                max_output_tokens=8192 # Ensure enough tokens for large JSON
            )
        )
        return ComparisonInsight.model_validate_json(response.text)
    except Exception as e:
        print(f"Error generating comparison insight: {e}")
        return ComparisonInsight(
            title="Error Generating Insight", 
            hypothesis="The model failed to generate a complete response. Please try selecting fewer papers or shorter abstracts.", 
            methodology="Error", 
            tabular_data="Error", 
            conclusion="Error", 
            key_findings=[]
        )
