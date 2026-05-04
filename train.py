import os
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, models, transforms
from torch.utils.data import DataLoader

# Paths
TRAIN_DIR = os.path.join('dataset', 'Training')
TEST_DIR = os.path.join('dataset', 'Testing')
MODEL_PATH = os.path.join('models', 'brain_tumor_model.pth')

# Hyperparameters
NUM_CLASSES = 4
BATCH_SIZE = 16
NUM_EPOCHS = 10
LEARNING_RATE = 1e-4
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Data transforms
train_transforms = transforms.Compose([
    transforms.RandomResizedCrop(224),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(15),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

test_transforms = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

# Dataset loaders
def create_dataloaders():
    train_dataset = datasets.ImageFolder(TRAIN_DIR, transform=train_transforms)
    test_dataset = datasets.ImageFolder(TEST_DIR, transform=test_transforms)

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True, num_workers=4, pin_memory=True)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False, num_workers=4, pin_memory=True)

    print(f'Training samples: {len(train_dataset)}, Testing samples: {len(test_dataset)}')
    print(f'Classes: {train_dataset.classes}')
    return train_loader, test_loader

# Build model
def build_model():
    model = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V2)
    num_ftrs = model.fc.in_features
    model.fc = nn.Linear(num_ftrs, NUM_CLASSES)
    return model.to(DEVICE)

# Train one epoch
def train_one_epoch(model, dataloader, criterion, optimizer, epoch):
    model.train()
    running_loss = 0.0
    running_corrects = 0
    total = 0

    for inputs, labels in dataloader:
        inputs = inputs.to(DEVICE)
        labels = labels.to(DEVICE)

        optimizer.zero_grad()
        outputs = model(inputs)
        loss = criterion(outputs, labels)
        _, preds = torch.max(outputs, 1)

        loss.backward()
        optimizer.step()

        running_loss += loss.item() * inputs.size(0)
        running_corrects += torch.sum(preds == labels.data).item()
        total += inputs.size(0)

    epoch_loss = running_loss / total if total else 0.0
    epoch_acc = running_corrects / total if total else 0.0
    print(f'Epoch {epoch+1}/{NUM_EPOCHS} - Train Loss: {epoch_loss:.4f} - Train Acc: {epoch_acc:.4f}')
    return epoch_loss, epoch_acc

# Evaluate on validation/test set
def evaluate(model, dataloader, criterion, epoch):
    model.eval()
    running_loss = 0.0
    running_corrects = 0
    total = 0

    with torch.no_grad():
        for inputs, labels in dataloader:
            inputs = inputs.to(DEVICE)
            labels = labels.to(DEVICE)

            outputs = model(inputs)
            loss = criterion(outputs, labels)
            _, preds = torch.max(outputs, 1)

            running_loss += loss.item() * inputs.size(0)
            running_corrects += torch.sum(preds == labels.data).item()
            total += inputs.size(0)

    epoch_loss = running_loss / total if total else 0.0
    epoch_acc = running_corrects / total if total else 0.0
    print(f'Epoch {epoch+1}/{NUM_EPOCHS} - Val Loss: {epoch_loss:.4f} - Val Acc: {epoch_acc:.4f}')
    return epoch_loss, epoch_acc

# Ensure output directories exist
def ensure_directories():
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

# Main training loop
def main():
    ensure_directories()
    train_loader, test_loader = create_dataloaders()
    model = build_model()
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)

    best_acc = 0.0
    for epoch in range(NUM_EPOCHS):
        train_one_epoch(model, train_loader, criterion, optimizer, epoch)
        _, val_acc = evaluate(model, test_loader, criterion, epoch)

        if val_acc > best_acc:
            best_acc = val_acc
            torch.save(model.state_dict(), MODEL_PATH)
            print(f'Model saved with validation accuracy: {best_acc:.4f}')

    print(f'Training complete. Best validation accuracy: {best_acc:.4f}')

if __name__ == '__main__':
    main()
