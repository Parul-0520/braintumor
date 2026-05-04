import torch
import torchvision.transforms as transforms
from torchvision.models import resnet50
import torch.nn as nn
from PIL import Image
import os

# Define the classes
CLASSES = ['glioma', 'meningioma', 'pituitary', 'no_tumor']

# Load the model
def load_model():
    model_path = os.path.join(os.path.dirname(__file__), 'models', 'brain_tumor_model.pth')
    model = resnet50(pretrained=False)
    num_ftrs = model.fc.in_features
    model.fc = nn.Linear(num_ftrs, len(CLASSES))
    model.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
    model.eval()
    return model

# Preprocess image
def preprocess_image(image_path):
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    image = Image.open(image_path).convert('RGB')
    return transform(image).unsqueeze(0)

# Predict
def predict(image_path, model):
    input_tensor = preprocess_image(image_path)
    with torch.no_grad():
        outputs = model(input_tensor)
        _, predicted = torch.max(outputs, 1)
        probabilities = torch.nn.functional.softmax(outputs, dim=1)
        confidence = probabilities[0][predicted].item()
    return CLASSES[predicted.item()], confidence

# Get description
def get_description(tumor_type):
    descriptions = {
        'glioma': 'Glioma is a type of tumor that occurs in the brain and spinal cord. It originates from glial cells.',
        'meningioma': 'Meningioma is a tumor that arises from the meninges, the membranes that surround the brain and spinal cord.',
        'pituitary': 'Pituitary tumors are abnormal growths that develop in the pituitary gland, affecting hormone production.',
        'no_tumor': 'No tumor detected. The MRI scan appears normal.'
    }
    return descriptions.get(tumor_type, 'Unknown')