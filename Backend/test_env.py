from dotenv import dotenv_values

config = dotenv_values(".env")
print(config)  # should show {'COHERE_API_KEY': 'xxxxxxx'}
