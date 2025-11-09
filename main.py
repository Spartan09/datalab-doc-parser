import asyncio
import os

from datalab_sdk import AsyncDatalabClient
from datalab_sdk.models import ConvertOptions
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


async def convert_document(api_key, file_path, options: ConvertOptions):
    async with AsyncDatalabClient(api_key=api_key) as client:
        result = await client.convert(file_path, options=options)
        return result


async def main():
    # Load API key from environment variable
    api_key = os.getenv("DATALAB_API_KEY")

    if not api_key:
        raise ValueError(
            "DATALAB_API_KEY environment variable not set. "
            "Please set it using: export DATALAB_API_KEY='your-api-key'"
        )

    # Load file path from environment variable
    file_path = os.getenv("DOCUMENT_FILE_PATH")

    if not file_path:
        raise ValueError(
            "DOCUMENT_FILE_PATH environment variable not set. "
            "Please set it using: export DOCUMENT_FILE_PATH='path/to/document.pdf'"
        )

    # Conversion options
    options = ConvertOptions(
        output_format="html",
    )

    result = await convert_document(api_key, file_path, options)
    result.save_output("output_folder/output", save_images=True)


if __name__ == "__main__":
    asyncio.run(main())
