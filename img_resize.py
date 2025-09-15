from PIL import Image

# Load the image
image = Image.open("port3.png")  # Replace with your filename

# Resize the image to 300x200
resized_image = image.resize((300, 200))

# Save the resized image
resized_image.save("resized_image.png")

print("Image has been resized and saved as 'resized_image.png'")
