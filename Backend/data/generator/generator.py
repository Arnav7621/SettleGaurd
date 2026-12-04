from schema_loader import initialize_schema

schema = initialize_schema()

df = schema["dataframe"]

print(df.shape)
print(df.columns.tolist())