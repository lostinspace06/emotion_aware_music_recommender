import os
import cv2
import shutil
import numpy as np
from sklearn.model_selection import train_test_split
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import csv
from collections import defaultdict

# Paths
RAW_DATA_DIR = "ml/data/raw/archive/train"
PROCESSED_DIR = "ml/data/processed"

# Final emotion mapping (merge angry + disgust)
label_map = {
    "angry": "angry_disgust",
    "disgust": "angry_disgust",
    "happy": "happy",
    "sad": "sad",
    "neutral": "neutral",
    "fear": "fear",
    "surprise": "surprise"
}

# Preprocessing parameters
IMG_SIZE = (48, 48)

# Augmentation for training
augmentor = ImageDataGenerator(
    rotation_range=10,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.1,
    horizontal_flip=True
)

def prepare_dataset():
    images, labels = [], []

    # Traverse raw dataset
    for class_name in os.listdir(RAW_DATA_DIR):
        class_path = os.path.join(RAW_DATA_DIR, class_name)
        if not os.path.isdir(class_path):
            continue

        mapped_label = label_map.get(class_name, None)
        if mapped_label is None:
            continue

        for img_name in os.listdir(class_path):
            img_path = os.path.join(class_path, img_name)
            try:
                img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                if img is None:
                    continue
                img = cv2.resize(img, IMG_SIZE)
                img = img.astype("float32") / 255.0
                images.append(img)
                labels.append(mapped_label)
            except Exception as e:
                print(f"Error processing {img_path}: {e}")

    images = np.array(images)
    labels = np.array(labels)
    print(f"Loaded {len(images)} images.")

    # Train/val/test split (70/15/15)
    X_temp, X_test, y_temp, y_test = train_test_split(
        images, labels, test_size=0.15, stratify=labels, random_state=42
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp, y_temp, test_size=0.176, stratify=y_temp, random_state=42
    )

    # Clear processed dir
    if os.path.exists(PROCESSED_DIR):
        shutil.rmtree(PROCESSED_DIR)
    for split in ["train", "val", "test"]:
        for label in np.unique(labels):
            os.makedirs(os.path.join(PROCESSED_DIR, split, label), exist_ok=True)

    # Dictionary to track counts for CSV
    dataset_counts = {"split": [], "class": [], "count": []}

    # Function to save images
    def save_split(X, y, split, augment=False):
        class_count = defaultdict(int)
        total = len(X)
        print(f"\nSaving {split} set ({total} images)...")

        for idx, (img, label) in enumerate(zip(X, y)):
            class_count[label] += 1

            save_path = os.path.join(PROCESSED_DIR, split, label, f"{idx}.png")
            cv2.imwrite(save_path, (img * 255).astype("uint8"))

            # Augmentation only for training
            if augment and split == "train":
                img_exp = np.expand_dims(img, axis=(0, -1))
                aug_iter = augmentor.flow(img_exp, batch_size=1)
                for aug_i in range(2):
                    aug_img = next(aug_iter)[0].reshape(IMG_SIZE)
                    aug_path = os.path.join(PROCESSED_DIR, split, label, f"{idx}_aug{aug_i}.png")
                    cv2.imwrite(aug_path, (aug_img * 255).astype("uint8"))
                    class_count[label] += 1

            # Print progress every 200 images
            if (idx + 1) % 200 == 0 or (idx + 1) == total:
                print(f"  Processed {idx + 1}/{total} images...")

        # Save counts for CSV
        for cls, count in class_count.items():
            dataset_counts["split"].append(split)
            dataset_counts["class"].append(cls)
            dataset_counts["count"].append(count)

        # Print split summary
        print(f"\n{split.upper()} set summary:")
        for cls, count in class_count.items():
            print(f"  {cls}: {count} images")

    # Save all splits
    save_split(X_train, y_train, "train", augment=True)
    save_split(X_val, y_val, "val")
    save_split(X_test, y_test, "test")

    # Save CSV report
    report_file = os.path.join(PROCESSED_DIR, "dataset_report.csv")
    with open(report_file, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["split", "class", "count"])
        for i in range(len(dataset_counts["split"])):
            writer.writerow([
                dataset_counts["split"][i],
                dataset_counts["class"][i],
                dataset_counts["count"][i]
            ])
    print(f"\nDataset report saved to {report_file}")
    print("Processing complete. Data saved under ml/data/processed/")

if __name__ == "__main__":
    prepare_dataset()
