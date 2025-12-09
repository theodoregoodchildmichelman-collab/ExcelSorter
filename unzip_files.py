import zipfile
import os
import shutil

ZIP_PATH = "Curriculum Documents/MACEDONIAN CLASS SYLLABI -20251209T183258Z-1-001.zip"
EXTRACT_DIR = "Curriculum Documents/Extracted"

def sanitize_filename(filename):
    # Try to decode as utf-8, if fails, use cp437 (common zip encoding)
    try:
        return filename.encode('cp437').decode('utf-8')
    except:
        return filename

def extract_zip():
    if not os.path.exists(EXTRACT_DIR):
        os.makedirs(EXTRACT_DIR)

    with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
        for file_info in zip_ref.infolist():
            # Skip directories
            if file_info.is_dir():
                continue
                
            # Original filename
            original_name = file_info.filename
            
            # Try to fix encoding
            try:
                # Zip files often use cp437 for filenames
                fixed_name = original_name.encode('cp437').decode('utf-8')
            except:
                fixed_name = original_name

            # Remove the top-level folder from the path if it exists
            # e.g. "MACEDONIAN CLASS SYLLABI /file.docx" -> "file.docx"
            base_name = os.path.basename(fixed_name)
            
            if not base_name:
                continue

            target_path = os.path.join(EXTRACT_DIR, base_name)
            
            print(f"Extracting {original_name} -> {target_path}")
            
            with zip_ref.open(file_info) as source, open(target_path, "wb") as target:
                shutil.copyfileobj(source, target)

if __name__ == "__main__":
    extract_zip()
