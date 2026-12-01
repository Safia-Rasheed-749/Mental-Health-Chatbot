from app.ai.llm.llm import get_llm


def test_chat_llm_does_not_apply_a_short_output_cap():
    llm = get_llm()

    assert llm.num_predict == -1
    assert llm.num_ctx == 4096
