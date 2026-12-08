# %%[markdown]
# # Main Script

# %%
from LingModel import model

# %%
def main():
    m = model.Model(num_lang=2, init_type="snowball")
    m.run(steps=10, draw=True)

# %%
main()
