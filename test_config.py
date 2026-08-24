from config import model

response = model.invoke("Say hello in one sentence.")

print(response.content)