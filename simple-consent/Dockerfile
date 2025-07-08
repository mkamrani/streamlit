FROM python:3.11-slim

WORKDIR /app

# Install Flask and requests
RUN pip install flask requests

# Copy the application
COPY app.py .

# Expose port 3000
EXPOSE 3000

# Run the application
CMD ["python", "app.py"] 