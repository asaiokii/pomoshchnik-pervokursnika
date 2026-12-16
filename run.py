import sys
from pathlib import Path

import streamlit.web.cli as stcli
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))
sys.argv = ["streamlit", "run", str(Path(__file__).with_name("app.py"))]
stcli.main()
