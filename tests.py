import pytest
import os
import json
from main import download_fritzbox_phonebook, transform_to_grandstream_xml

@pytest.mark.skip(reason="just for local connection testing")
def test_fritzbox_connection():
    contacts = download_fritzbox_phonebook(
        "myhostname",
        "myusername",
        "mypassword"
    )
    print(contacts)
    assert True == True

def test_convert_contacts():
    input = json.load(open(os.path.join("testdata", "test_contacts.json"), "r"))
    exp_output = open(os.path.join("testdata", "test_output.xml"), "r").read()

    output = transform_to_grandstream_xml(input)

    def postprocess(data: str) -> bytes:
        return data.replace("\r", "").replace("\n", "").replace("\t", "").replace(" ", "").encode("utf-8")

    assert postprocess(output.decode("utf-8")) == postprocess(exp_output)
