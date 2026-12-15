from ontology_engine import get_topics, get_topic_details, recommend_topic

def test_topics_available():
    assert len(get_topics()) >= 5

def test_topic_details():
    details = get_topic_details("Variables")
    assert details["description"]
    assert details["objectives"]

def test_recommendation():
    topics = ["Variables", "Data Types", "Loops"]
    assert recommend_topic({"Variables"}, topics) == "Data Types"
