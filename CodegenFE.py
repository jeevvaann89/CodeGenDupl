import gradio as gr
import base64

# Function to encode the image to Base64
def get_base64_image(image_path):
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode("utf-8")
    return f"data:image/png;base64,{encoded_string}"

# Path to your image
image_path = "C:\\Users\\jeevan\\OneDrive\\Documents\\book\\python\\BrowserUse\\TCSimage1.png"

# Get the Base64 string
base64_image_data = get_base64_image(image_path)

with gr.Blocks() as demo:
    # Embed the Base64 data directly in the Markdown block
    gr.Markdown(f"<img src='{base64_image_data}' width='100' height='100'>")

demo.launch()