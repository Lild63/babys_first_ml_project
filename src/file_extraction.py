import outlines
import ollama
from unstructured.partition.pdf import partition_pdf
from unstructured.cleaners.core import clean, clean_non_ascii_chars, replace_unicode_quotes, clean_extra_whitespace, group_broken_paragraphs
from unstructured.documents import ListItem
import spacy
import re
from validation import FileLevel

class FileExtraction:
    def __init__(self) -> None:
        num_list_elements = 0

filename = "AIRCRAFT_MAINTENANCE_CHAPTER.PDF"

def retrieve_file_content(self, filename, strategy, content_type="application/pdf", languages=["eng"]):
    elements = partition_pdf(filename=filename, content_type=content_type, strategy=strategy, languages=languages)
    
    for i, e in enumerate(elements, 1):
        if e.tage == ListItem:
            self.num_list_elements += 1
        if re.match(r"^-\s[A-Z]", e.text) or re.match(r"^[0-9].\s[A-Z]", e.text):
            self.num_list_elements += 1
        else:
            matches = re.findall(r"-\s[A-Z][^-\n]*", e.text)
            self.num_list_elements += len(matches)

    my_string = "\n".join([str(el) for el in elements])
    my_string = clean_non_ascii_chars(my_string)
    my_string = replace_unicode_quotes(my_string)
    # my_string = group_broken_paragraphs(my_string)
    # my_string = clean_extra_whitespace(my_string)
    cleaned_text = clean(text=my_string, trailing_punctuation=False, lowercase=False, bullets=True, dashes=True)

    
def get_sentences(cleaned_text):
    nlp = spacy.load("en_core_web_sm")
    doc = nlp(cleaned_text)
    sentences = list(map(str, doc.sents))
    

def extract_fields(prompt, llama_model, cleaned_text, sentences):
    model = outlines.from_ollama(ollama.Client(), llama_model)
    prompt = prompt.format(cleaned_text, sentences)
    response = model(prompt, FileLevel, options={"temperature": 0, "top_p": 1.0}) 
    return response

