import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

client = Hindsight(
    base_url=os.getenv("HINDSIGHT_BASE_URL"),
    api_key=os.getenv("HINDSIGHT_API_KEY")
)

bank_id = os.getenv("HINDSIGHT_BANK_ID")

try:
    # Create a Hindsight memory bank
    bank = client.create_bank(
        bank_id=bank_id,
        name="FORESIGHT Demo"
    )
    print("Memory bank created:", bank.bank_id)

    # Store a test memory
    client.retain(
        bank_id=bank_id,
        content="FORESIGHT test: A sample project task was estimated at 5 days."
    )
    print("Memory stored successfully!")

    # Retrieve the memory
    result = client.recall(
        bank_id=bank_id,
        query="What was the estimated duration of the sample project task?"
    )

    print("\nRetrieved memories:")
    for memory in result.results:
        print("-", memory.text)

except Exception as e:
    print("Hindsight connection failed:", e)

finally:
    client.close()