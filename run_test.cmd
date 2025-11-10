@echo off
REM Windows cmd script to run the pipeline and tests
python -m pip install -r requirements.txt
python run.py --input images --output output
pytest -q
echo Tests complete
