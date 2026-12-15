from pathlib import Path
from owlready2 import get_ontology, Thing, sync_reasoner_pellet
from owlready2 import World

ONTOLOGY_PATH = Path(__file__).parent / "ontology" / "python_tutor.owl"
_onto = None
_load_error = None

def load_ontology():
    global _onto, _load_error
    if _onto is not None:
        return _onto
    try:
        _onto = get_ontology(ONTOLOGY_PATH.resolve().as_uri()).load()
        return _onto
    except Exception as exc:
        _load_error = str(exc)
        return None

def get_topics():
    onto = load_ontology()
    if onto is None:
        return ["Variables", "Data Types", "Conditional Statements", "Loops", "Functions"]
    try:
        return sorted([x.name.replace("_", " ") for x in onto.Topic.instances()])
    except Exception:
        return ["Variables", "Data Types", "Conditional Statements", "Loops", "Functions"]

FALLBACK = {
 "Variables": {"description":"A variable is a named reference used to store a value for later use.", "objectives":["Create and assign variables","Follow Python naming rules","Use variables in expressions"], "example":"student_name = 'Asha'\nscore = 10\nprint(student_name, score)", "key_concept":"The assignment operator = binds a name to an object."},
 "Data Types": {"description":"Python values have types that determine the operations available to them.", "objectives":["Identify common built-in types","Distinguish integers, floats, strings and Booleans","Use type() to inspect values"], "example":"age = 21\nprice = 9.99\nname = 'Asha'\nis_enrolled = True\nprint(type(age))", "key_concept":"Common built-in types include int, float, str and bool."},
 "Conditional Statements": {"description":"Conditional statements select which block of code executes based on Boolean expressions.", "objectives":["Use if and else","Construct elif branches","Evaluate comparison expressions"], "example":"score = 72\nif score >= 80:\n    print('High')\nelif score >= 50:\n    print('Pass')\nelse:\n    print('Retry')", "key_concept":"Indentation defines the body of each conditional branch."},
 "Loops": {"description":"Loops repeat a block of code while iterating over data or while a condition remains true.", "objectives":["Use for loops with sequences","Use range()","Understand break"], "example":"for number in range(3):\n    print(number)", "key_concept":"A for loop obtains items from an iterable one at a time."},
 "Functions": {"description":"Functions package reusable operations behind a name and can accept parameters and return results.", "objectives":["Define functions with def","Pass arguments","Return a value"], "example":"def square(number):\n    return number * number\n\nprint(square(4))", "key_concept":"Parameters are declared in the function definition; arguments are supplied when calling it."}
}

def get_topic_details(topic):
    onto = load_ontology()
    if onto:
        try:
            inst = next(x for x in onto.Topic.instances() if x.name.replace("_"," ") == topic)
            def first(prop):
                vals = getattr(inst, prop, [])
                return str(vals[0]) if vals else ""
            objectives = [str(x) for x in getattr(inst, "hasObjective", [])]
            return {"description": first("description") or FALLBACK[topic]["description"],
                    "objectives": objectives or FALLBACK[topic]["objectives"],
                    "example": first("exampleCode") or FALLBACK[topic]["example"],
                    "key_concept": first("keyConcept") or FALLBACK[topic]["key_concept"]}
        except Exception:
            pass
    return FALLBACK.get(topic, FALLBACK["Variables"])

def recommend_topic(mastered, topics=None):
    topics = topics or get_topics()
    for topic in topics:
        if topic not in mastered:
            return topic
    return topics[0] if topics else "Variables"

def ontology_status():
    onto = load_ontology()
    if onto:
        return f"Loaded successfully: {ONTOLOGY_PATH.name}. Ontology IRI: {onto.base_iri}"
    return f"Fallback lesson content is active. Ontology load issue: {_load_error or 'Unknown error'}"
