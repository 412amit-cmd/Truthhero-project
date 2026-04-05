from fastapi import APIRouter, HTTPException
from app.document_parser import convert_to_json
from app.block_classifier_pipeline import process_document
import os, json

router = APIRouter()

@router.post("/process_document")
async def process_uploaded_document(file_path: str):
    """
    Full pipeline: Convert document → JSON → Classified JSON
    """
    try:
        # Step 1: Convert to JSON
        json_path = convert_to_json(file_path)
        if not os.path.exists(json_path):
            raise FileNotFoundError(f"JSON not created for {file_path}")

        # Step 2: Load parsed JSON
        with open(json_path, "r", encoding="utf-8") as f:
            doc = json.load(f)

        # Step 3: Run classification
        classified = process_document(doc)
        output_path = json_path.replace(".json", "_classified.json")

        # Step 4: Save final classified JSON
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(classified, f, indent=2, ensure_ascii=False)

        return {
            "status": "success",
            "original_file": file_path,
            "parsed_json": json_path,
            "classified_output": output_path,
            "result_preview": classified
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
