"""Map catalogue labels to structured filters before SQL and pagination."""
import re

def search_terms(query, cuisine):
    jain = veg = gluten = False
    def clean(value):
        nonlocal jain, veg, gluten
        if not value:
            return None
        text = re.sub(r"[-_ ]+", " ", value.strip().lower())
        if not re.fullmatch(r"(?:jain(?: friendly)?|vegetarian|veg|gluten free|without gluten|no gluten|light|food|options?|dishes|lunch|meal|dinner|breakfast|and|,|&| )+", text):
            return value
        if not re.search(r"\b(jain|vegetarian|veg|gluten)\b", text):
            return value
        jain |= "jain" in text
        veg |= "veg" in text
        gluten |= "gluten" in text
        return None
    query, cuisine = clean(query), clean(cuisine)
    if (query or "").strip().lower() in {"dessert","desserts","sweet dish","something sweet"}:
        if not cuisine or cuisine.strip().lower() in {"dessert","desserts"}:
            query, cuisine = None, "Desserts"
    return query, cuisine, jain, veg, gluten
