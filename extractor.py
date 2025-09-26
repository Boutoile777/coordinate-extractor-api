# Fichier : extractor.py
# Logique d'extraction des coordonnées via l'API Gemini.

import json
from PIL import Image
from google import genai
from google.genai import types
import os

# -----------------------------------------------------
# 1. Définition du Schéma JSON (Le même que dans Colab pour garantir le format)
# -----------------------------------------------------
COORDINATE_SCHEMA = types.Schema(
    type=types.Type.ARRAY,
    description="Liste des coordonnées extraites du tableau COORDONNEES.",
    items=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "Point": types.Schema(type=types.Type.STRING, description="Le nom du point, ex: B1"),
            "X": types.Schema(type=types.Type.STRING, description="La coordonnée X"),
            "Y": types.Schema(type=types.Type.STRING, description="La coordonnée Y"),
        },
        required=["Point", "X", "Y"],
    ),
)
# -----------------------------------------------------

def extract_coordinates_from_image(image_file_path: str, api_key: str) -> dict:
    """
    Fonction principale du backend. Elle prend le chemin d'une image stockée
    temporairement et la clé API pour extraire les coordonnées.

    Args:
        image_file_path (str): Le chemin local de l'image à traiter (dans le dossier 'uploads').
        api_key (str): La clé secrète de l'API Gemini, lue à partir du fichier .env.

    Returns:
        dict: Les coordonnées extraites (liste de dictionnaires) ou un dictionnaire d'erreur.
    """
    try:
        # 1. Initialisation du client avec la clé fournie par le backend (Flask/app.py)
        client = genai.Client(api_key=api_key) 
        
        # 2. Ouvrir l'image
        img = Image.open(image_file_path)

        # 3. Définir le prompt
        prompt = (
            "Extrait toutes les coordonnées X et Y du tableau intitulé 'COORDONNEES' pour "
            "chaque point et retourne-les STRICTEMENT dans le format JSON spécifié."
        )

        # 4. Appel à l'API Gemini avec le schéma de réponse
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[prompt, img],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=COORDINATE_SCHEMA,
            ),
        )
        
        # 5. Le contenu de la réponse est une chaîne JSON valide, on la décode.
        return json.loads(response.text)

    except Exception as e:
        # Retourne un message d'erreur si l'API, l'image ou le traitement échoue
        return {"error": f"Erreur d'extraction (Gemini API ou Image) : {str(e)}"}