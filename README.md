# CoachMeConfident
This project implements a serverless, AI-driven platform designed to analyze human body landmarks and posture from presentation videos to objectively assess and provide actionable feedback on confidence levels. It is built entirely on Google Cloud Platform, leveraging the power of specialized AI Agents and the Gemini API.

## Features

Posture and Landmark Analysis: Uses a trained Machine Learning model to classify confidence levels (Confident, Neutral, Low) based on key body features extracted from video.
AI-Driven Feedback: Leverages the Gemini API (via AI Studio) to generate personalized, detailed coaching advice and improvement tips.
Serverless and Scalable: Deploys the entire pipeline on Google Cloud Run for automatic scaling and cost efficiency.
Microservice Architecture: Utilizes distinct AI Agents for processing (Assessment) and feedback (Generation).

## System Architecture and Components

The AI-Powered Confidence Coach utilizes a robust, serverless microservices architecture on Google Cloud Platform (GCP). The system is designed around a core Assessment Agent that integrates Machine Learning classification with Large Language Model (LLM) reasoning to deliver personalized coaching feedback.

1. Data and Model Components
ML Intelligence: The core classification engine is the trained RandomForestClassifier model, saved as the confidence_model.joblib artifact. This model analyzes the posture features extracted from the input video to classify the user's confidence level (Confident, Neutral, or Low).

2. Data Storage (Cloud Storage - GCS): This serves as the primary data lake for persistent storage. It holds the essential ML model artifacts (all .joblib files) needed by the Assessment Agent and stores raw video files uploaded by the candidate, along with any temporary feature files generated during the analysis.

3. Database (Cloud SQL / Firestore - Optional): Used for long-term data persistence. This component stores structured data such as user profiles, historical coaching scores, detailed analysis logs, and trend reports, enabling users to track their progress over time.

4. Serverless Compute and Core Logic
Compute Engine (Google Cloud Run): This is the execution environment for the serverless backend. It hosts the containerized Assessment Agent, which is built using FastAPI. Cloud Run automatically scales the service based on demand, handling the entire processing pipeline: receiving video, executing the feature extraction logic, loading and serving the ML model, and orchestrating the final AI feedback call.

5. AI Reasoning and Feedback
AI Intelligence (Google AI Studio - Gemini API): This component acts as the reasoning and feedback engine. The Assessment Agent calls the Gemini API, providing the ML prediction and the raw posture features. Gemini then synthesizes this technical data into clear, actionable, and personalized natural language coaching feedback and improvement tips.

6. Deployment and Management
Code & Container Management (Artifact Registry / Cloud Build): These services manage the Continuous Integration/Continuous Deployment (CI/CD) pipeline. Cloud Build automates the process of building the Docker image for the Assessment Agent, and Artifact Registry serves as the secure, private repository for storing and versioning these container images before they are deployed to Cloud Run.

## Prerequisites

Before starting, ensure you have the following installed and configured:
1. Google Cloud SDK: Authenticated and configured with your project.
2. Docker: Installed locally.
3. Python 3.11+: For local development and scripting.
4. A GCP Project: With Cloud Run API, Cloud Build API, Artifact Registry API, and Cloud Storage API enabled.
5. Gemini API Key: An active API key obtained from Google AI Studio.

## Step-by-Step Deployment Process

The deployment involves three main phases: ML Model Preparation, Containerization, and Cloud Run Deployment.

### Phase 1: Machine Learning Model Preparation
This phase trains the confidence classification model using the confidence_features.csv dataset and stores the artifacts.Install Dependencies:Bashpip install pandas scikit-learn joblib category_encoders
Run Training Script: Execute the train_model.py script to generate confidence_model.joblib, feature_encoder.joblib, and label_encoder.joblib.Bashpython train_model.py
Create GCS Bucket: Create a bucket to store the model artifacts.BashGCS_BUCKET="your-confidence-coach-bucket"
gcloud storage buckets create gs://$GCS_BUCKET --location=us-central1
Upload Model Artifacts:Bashgcloud storage cp *.joblib gs://$GCS_BUCKET/models/

### Phase 2: Assessment Agent Development
The backend is hosted by the Assessment Agent (FastAPI) which orchestrates the ML prediction and AI feedback.Develop Agent Code: The main.py script (FastAPI application) includes the following core logic:
Loads the model artifacts from GCS during service startup.Defines the /analyze-presentation endpoint to receive video input.
Calls the Feature Extraction Logic (simulated or real media analysis).
Calls the ML Model to predict the confidence level.
Calls the Feedback Generator Agent (Gemini API) with the result and raw features to create personalized feedback.
Create Dockerfile and requirements.txt: Define the necessary dependencies (FastAPI, scikit-learn, google-genai, etc.) and the build environment.

### Phase 3: Build and Deploy to Cloud RunSet Environment Variables: Define key variables for deployment.BashPROJECT_ID="your-gcp-project-id"
REGION="us-central1"
SERVICE_NAME="confidence-coach-agent"
IMAGE_TAG="gcr.io/$PROJECT_ID/$SERVICE_NAME:latest"

Build and Push Docker Image:
Use Cloud Build to create and push the container image to Artifact Registry.Bashgcloud builds submit --tag $IMAGE_TAG --project $PROJECT_ID
Deploy to Cloud Run: Deploy the containerized agent, setting the necessary environment variables for GCS access and the Gemini API Key (stored securely, ideally in Secret Manager).
Bash# Note: Replace 'YOUR_GEMINI_API_KEY_SECRET' with the actual secret ID or key
gcloud run deploy $SERVICE_NAME \
  --image $IMAGE_TAG \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --set-env-vars GCS_BUCKET_NAME=$GCS_BUCKET,GEMINI_API_KEY=YOUR_GEMINI_API_KEY_SECRET \
  --memory 1Gi \
  --project $PROJECT_ID
  
💡 UsageOnce deployed, the Cloud Run service provides a public URL (e.g., https://confidence-coach-agent-xyz.a.run.app). The frontend application (not detailed here) or a cURL command can post a video file to the endpoint:Bash# Example cURL command for testing the deployed endpoint
SERVICE_URL="https://confidence-coach-agent-xyz.a.run.app"
curl -X POST "$SERVICE_URL/analyze-presentation" \
     -H "Content-Type: multipart/form-data" \
     -F "video=@/path/to/your/presentation.mp4"

The service will return a JSON object containing the predicted confidence_level, a numerical score, and the detailed, personalized feedback generated by the Gemini-powered Feedback Generator Agent.
