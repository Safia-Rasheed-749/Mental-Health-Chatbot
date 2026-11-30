# -*- coding: utf-8 -*-
import streamlit.components.v1 as components
import os

_RELEASE = True

if _RELEASE:
    parent_dir = os.path.dirname(os.path.abspath(__file__))
    build_dir = os.path.join(parent_dir, "frontend/dist")
    _component_func = components.declare_component(
        "sticky_chat",
        path=build_dir
    )
else:
    _component_func = components.declare_component(
        "sticky_chat",
        url="http://localhost:5173"
    )

def sticky_chat_bar(key=None, initial_text=""):
    return _component_func(
        key=key,
        default=None,
        initial_text=initial_text
    )
