# Dockerfile: the "recipe" that builds the CertiChain image

# 1. Base image: official Python 3.12, "slim" version (lighter, so smaller)
FROM python:3.12-slim

# 2. Working folder in the container: all the following commands run in /app
WORKDIR /app

# 3. First copy the list of libraries on its own (the dot "." = the current folder, /app)
COPY requirements.txt .

# 4. Install the libraries (Flask, Redis); --no-cache-dir avoids keeping useless files
#    This step is cached: it is only redone if requirements.txt changes
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the application code
COPY app.py .

# 6. Copy the folder of HTML pages
COPY templates/ templates/

# Version shown at the bottom of the page (the pipeline will put the commit ID here)
ARG VERSION=dev
ENV APP_VERSION=$VERSION

# 7. State that the application listens on port 5000 (documentation for whoever reads the image)
EXPOSE 5000

# 8. Command run when the container starts: start Flask
#    --host=0.0.0.0 : accept connections coming from outside the container (otherwise unreachable)
#    --port=5000    : listen on port 5000
CMD ["flask", "--app", "app", "run", "--host=0.0.0.0", "--port=5000"]
