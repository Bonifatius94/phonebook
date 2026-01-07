import pytest
import os
import json
from main import download_fritzbox_phonebook, \
    transform_to_grandstream_xml, transform_to_openscape_xml

@pytest.mark.skip(reason="just for local connection testing")
def test_fritzbox_connection():
    contacts = download_fritzbox_phonebook(
        "myhostname",
        "myusername",
        "mypassword"
    )
    print(contacts)
    assert True == True

def test_convert_contacts_grandstream():
    input = json.load(open(os.path.join("testdata", "test_contacts.json"), "r"))
    exp_output = open(os.path.join("testdata", "test_output_grandstream.xml"), "r").read()
    output = transform_to_grandstream_xml(input)
    assert postprocess(output.decode("utf-8")) == postprocess(exp_output)

def test_convert_contacts_openscape():
    input = json.load(open(os.path.join("testdata", "test_contacts.json"), "r"))
    exp_output = open(os.path.join("testdata", "test_output_openscape.xml"), "r").read()
    output = transform_to_openscape_xml(input)
    assert postprocess(output.decode("utf-8")) == postprocess(exp_output)

def postprocess(data: str) -> bytes:
        return data.replace("\r", "").replace("\n", "").replace("\t", "").replace(" ", "").encode("utf-8")
