#!/bin/bash
# Google Cloud Platform Setup Script for Multi-Agent Assistant
# Run this in Google Cloud Shell or with gcloud CLI configured

set -e

echo "=================================================="
echo "Multi-Agent Assistant - GCP Setup"
echo "=================================================="

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "Error: gcloud CLI not found. Please install it first."
    exit 1
fi

# Get or set project ID
if [ -z "$PROJECT_ID" ]; then
    echo "Enter your Google Cloud Project ID:"
    read PROJECT_ID
fi

echo "Using project: $PROJECT_ID"
gcloud config set project $PROJECT_ID

# Set region
REGION=${REGION:-us-central1}
echo "Using region: $REGION"

# Enable required APIs
echo ""
echo "🔧 Enabling required APIs..."
gcloud services enable \
    aiplatform.googleapis.com \
    run.googleapis.com \
    cloudbuild.googleapis.com \
    secretmanager.googleapis.com \
    bigquery.googleapis.com \
    alloydb.googleapis.com

echo "   APIs enabled successfully!"

# Create a service account for the application
SA_NAME="multi-agent-assistant"
SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

echo ""
echo "👤 Creating service account..."
if ! gcloud iam service-accounts describe $SA_EMAIL &> /dev/null; then
    gcloud iam service-accounts create $SA_NAME \
        --display-name="Multi-Agent Assistant Service Account"
    echo "   Service account created: $SA_EMAIL"
else
    echo "   Service account already exists: $SA_EMAIL"
fi

# Grant necessary roles
echo ""
echo "🔐 Granting IAM roles..."
ROLES=(
    "roles/aiplatform.user"
    "roles/bigquery.user"
    "roles/run.invoker"
    "roles/secretmanager.secretAccessor"
)

for role in "${ROLES[@]}"; do
    gcloud projects add-iam-policy-binding $PROJECT_ID \
        --member="serviceAccount:$SA_EMAIL" \
        --role="$role" \
        --quiet
    echo "   Granted: $role"
done

# Create secrets (if needed)
echo ""
echo "🔒 Setting up secrets..."

# Check if MODEL_NAME secret exists
if ! gcloud secrets describe MODEL_NAME &> /dev/null 2>&1; then
    echo "gemini-2.5-flash" | gcloud secrets create MODEL_NAME --data-file=-
    echo "   Created MODEL_NAME secret"
fi

# Create .env file for local development
echo ""
echo "📄 Creating .env file..."
cat > .env << EOF
GOOGLE_CLOUD_PROJECT=$PROJECT_ID
GOOGLE_CLOUD_LOCATION=$REGION
GOOGLE_GENAI_USE_VERTEXAI=1
MODEL_NAME=gemini-2.5-flash
DATABASE_URL=sqlite:///./data/assistant.db
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=true
LOG_LEVEL=INFO
EOF

echo "   .env file created"

# Deploy to Cloud Run (optional)
echo ""
echo "Would you like to deploy to Cloud Run now? (y/n)"
read DEPLOY_CHOICE

if [ "$DEPLOY_CHOICE" = "y" ]; then
    echo ""
    echo "🚀 Building and deploying to Cloud Run..."
    
    # Build the container
    gcloud builds submit --tag gcr.io/$PROJECT_ID/multi-agent-assistant
    
    # Deploy to Cloud Run
    gcloud run deploy multi-agent-assistant \
        --image gcr.io/$PROJECT_ID/multi-agent-assistant \
        --platform managed \
        --region $REGION \
        --allow-unauthenticated \
        --service-account $SA_EMAIL \
        --set-env-vars "GOOGLE_CLOUD_PROJECT=$PROJECT_ID,GOOGLE_CLOUD_LOCATION=$REGION,GOOGLE_GENAI_USE_VERTEXAI=1"
    
    # Get the service URL
    SERVICE_URL=$(gcloud run services describe multi-agent-assistant \
        --platform managed \
        --region $REGION \
        --format 'value(status.url)')
    
    echo ""
    echo "✅ Deployment complete!"
    echo "   Service URL: $SERVICE_URL"
    echo "   API Docs: ${SERVICE_URL}/docs"
else
    echo "Skipping deployment."
fi

echo ""
echo "=================================================="
echo "Setup Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo "1. Review the .env file and update any values"
echo "2. Run locally: python scripts/setup_local.py"
echo "3. Start the server: python -m api.main"
echo "4. Or use ADK: adk web agents"
echo ""
