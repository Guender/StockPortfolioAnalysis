FROM python:3.11

WORKDIR /workspace

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt && pip install openbb

# Install OpenBB Seeking Alpha extension if needed
# RUN python -m openbb extension install seeking_alpha

COPY . .

CMD [ "bash" ]