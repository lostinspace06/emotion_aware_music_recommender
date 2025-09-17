import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, Input
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint, LearningRateScheduler
from sklearn.utils import class_weight
import math

# ---------------------------
# Paths and Parameters
# ---------------------------
PROCESSED_DIR = "ml/data/processed"
IMG_SIZE = (96, 96)  # fixed size
BATCH_SIZE = 32
NUM_CLASSES = 6
LABEL_SMOOTHING = 0.1
MIXUP_ALPHA = 0.2
EPOCHS_TOP = 25
EPOCHS_FINE = 20

# ---------------------------
# Mixup Generator
# ---------------------------
def mixup_generator(generator, alpha=MIXUP_ALPHA):
    while True:
        batch_x, batch_y = next(generator)
        lam = np.random.beta(alpha, alpha)
        index = np.random.permutation(batch_x.shape[0])
        mixed_x = lam * batch_x + (1 - lam) * batch_x[index]
        mixed_y = lam * batch_y + (1 - lam) * batch_y[index]
        yield mixed_x, mixed_y

# ---------------------------
# Cosine Annealing LR
# ---------------------------
def cosine_annealing(epoch, lr_max=1e-4, epochs=EPOCHS_TOP):
    lr_min = 1e-6
    lr = lr_min + 0.5*(lr_max - lr_min)*(1 + math.cos(math.pi * epoch / epochs))
    return lr

# ---------------------------
# Data Generators
# ---------------------------
def create_generators(img_size=IMG_SIZE):
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=25,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        brightness_range=[0.6,1.4],
        channel_shift_range=30,
        fill_mode='nearest'
    )

    val_test_datagen = ImageDataGenerator(rescale=1./255)

    train_generator = train_datagen.flow_from_directory(
        os.path.join(PROCESSED_DIR, "train"),
        target_size=img_size,
        color_mode="rgb",
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        shuffle=True
    )

    val_generator = val_test_datagen.flow_from_directory(
        os.path.join(PROCESSED_DIR, "val"),
        target_size=img_size,
        color_mode="rgb",
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        shuffle=False
    )

    test_generator = val_test_datagen.flow_from_directory(
        os.path.join(PROCESSED_DIR, "test"),
        target_size=img_size,
        color_mode="rgb",
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        shuffle=False
    )

    return train_generator, val_generator, test_generator

# ---------------------------
# Class Weights
# ---------------------------
train_gen_temp, _, _ = create_generators()
y_train_labels = train_gen_temp.classes
class_weights_array = class_weight.compute_class_weight(
    class_weight='balanced',
    classes=np.unique(y_train_labels),
    y=y_train_labels
)
class_weights = dict(enumerate(class_weights_array))
print("Class weights:", class_weights)

# ---------------------------
# Model Setup
# ---------------------------
base_model = ResNet50(weights='imagenet', include_top=False, input_tensor=Input(shape=(IMG_SIZE[0], IMG_SIZE[1], 3)))
x = base_model.output
x = GlobalAveragePooling2D()(x)
x = Dropout(0.5)(x)
predictions = Dense(NUM_CLASSES, activation='softmax')(x)
model = Model(inputs=base_model.input, outputs=predictions)

# Freeze all base layers
for layer in base_model.layers:
    layer.trainable = False

# ---------------------------
# Callbacks
# ---------------------------
callbacks_top = [
    EarlyStopping(monitor='val_accuracy', patience=7, restore_best_weights=True),
    ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=4, min_lr=1e-6),
    LearningRateScheduler(lambda epoch: cosine_annealing(epoch, lr_max=1e-4, epochs=EPOCHS_TOP)),
    ModelCheckpoint("ml/best_resnet50_top.h5", monitor='val_accuracy', save_best_only=True)
]

# ---------------------------
# Step 1: Train Top Layers
# ---------------------------
print("=== Training top layers ===")
train_generator, val_generator, test_generator = create_generators()

model.compile(
    optimizer=Adam(learning_rate=1e-4),
    loss=tf.keras.losses.CategoricalCrossentropy(label_smoothing=LABEL_SMOOTHING),
    metrics=['accuracy']
)

history_top = model.fit(
    mixup_generator(train_generator),
    steps_per_epoch=len(train_generator),
    epochs=EPOCHS_TOP,
    validation_data=val_generator,
    callbacks=callbacks_top
)

# ---------------------------
# Step 2: Fine-tune Last 100 Layers
# ---------------------------
print("=== Fine-tuning last 100 layers ===")
for layer in base_model.layers[-100:]:
    layer.trainable = True

model.compile(
    optimizer=Adam(learning_rate=5e-5),
    loss=tf.keras.losses.CategoricalCrossentropy(label_smoothing=LABEL_SMOOTHING),
    metrics=['accuracy']
)

callbacks_fine = [
    EarlyStopping(monitor='val_accuracy', patience=5, restore_best_weights=True),
    ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=3, min_lr=1e-6),
    ModelCheckpoint("ml/final_resnet50.h5", monitor='val_accuracy', save_best_only=True)
]

history_fine = model.fit(
    mixup_generator(train_generator),
    steps_per_epoch=len(train_generator),
    epochs=EPOCHS_FINE,
    validation_data=val_generator,
    callbacks=callbacks_fine
)

# ---------------------------
# Evaluate on Test
# ---------------------------
test_loss, test_acc = model.evaluate(test_generator)
print(f"Test Accuracy: {test_acc*100:.2f}%")

# Save final model
model.save("ml/final_resnet50.h5")
print("Final model saved to ml/final_resnet50.h5")
