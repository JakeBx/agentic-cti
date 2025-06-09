# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container at /app
COPY requirements.txt .

RUN apt-get update -y && apt-get install libmagic1 libmagic-dev git -y

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application's code
COPY . .

# Make port 7860 available to the world outside this container
EXPOSE 7861

# Run smol_agent.py when the container launches
CMD ["python", "dashboard.py"]