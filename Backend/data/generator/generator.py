from schema_loader import initialize_schema

# ---------------------------------
# load generators for individual sections

from generator_a import generate_a
from generator_b import generate_b
from generator_c import generate_c
from generator_d import generate_d
from generator_e import generate_e
from generator_f import generate_f
from generator_g import generate_g

'''
Generates Trades Dataset for n records
'''

# ---------------------------------
# generate dataset

def generate_dataset(n: int):

    '''
    Generate Dataset
    '''

    # load schema
    schema = initialize_schema()
    # empty dataframe
    df = schema["dataframe"]

    # generate individual sections
    df = generate_a(df, n)
    df = generate_b(df, n)
    df = generate_c(df, n)
    df = generate_d(df, n)
    df = generate_e(df, n)
    df = generate_f(df, n)
    df = generate_g(df, n)

    return df

'''
# [Testing]
print(df.shape)
print(df)
'''

if __name__ == "__main__":
    dataset = generate_dataset(1000)
    print(dataset.head())