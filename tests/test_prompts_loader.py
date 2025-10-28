from prompts.loader import load_prompt

def test_load_prompt_default():
    txt = load_prompt(None)
    assert isinstance(txt, str)
    assert "Bozeman Tower" in txt


def test_load_prompt_missing_file():
    txt = load_prompt("__does_not_exist__.txt")
    assert isinstance(txt, str)
    assert "Bozeman Tower" in txt
