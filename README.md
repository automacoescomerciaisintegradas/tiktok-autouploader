
# TikTok Video Uploader Bot

This Python script automates the process of uploading videos to TikTok using Selenium and Chrome WebDriver. The bot allows you to log in manually, then automatically uploads a video to your TikTok account.

## Features
- Manual login process for added security.
- Automatic video uploading with customizable captions.
- Error handling and retry mechanism for failed uploads.

## Prerequisites

Before you can run the script, ensure you have the following installed:

- Python 3.x
- Google Chrome
- `pip` (Python package installer)

### Required Python Packages

Install the required packages using pip:

```bash
pip install selenium requests webdriver-manager
```

## Usage

1. **Download the script**: Clone the repository or download the script directly.

   ```bash
   git clone https://github.com/yourusername/tiktok-video-uploader-bot.git
   cd tiktok-video-uploader-bot
   ```

2. **Edit the Script**:
   - Modify the `video_path` in the `upload()` function to point to the video you want to upload.
   - Ensure you have a `caption.txt` file in the same directory as the script, containing the captions or hashtags you want to add to the video.

3. **Run the Script**:
   - Open a terminal in the directory containing the script.
   - Run the script using Python:

   ```bash
   python tiktok_uploader.py
   ```

4. **Manual Login**:
   - The script will open a Chrome window and navigate to TikTok's login page.
   - You will have 50 seconds to log in manually.
   - Once logged in, the bot will proceed to upload the video automatically.

## Customization

### Video Path

You need to update the video path in the `upload()` function to point to your video file.

```python
upload(r"C:\Users\yourusername\Videos\your-video-here.mov")
```

### Captions

The bot reads captions from a `caption.txt` file. Each line in the file should be a separate caption or hashtag.

## Public Data Pipeline (TikAPI or TikTok Ads API)

This project also includes a pipeline to collect data and generate `caption.txt` automatically, with two backend options:
- `tikapi`: non-official REST API with `X-API-KEY`
- `ads`: official TikTok Ads API with `Access-Token`

### Configure environment

```bash
copy .env.example .env
```

Edit `.env` with your key values and endpoint paths.

### Dry run (no external request)

```bash
python run_pipeline.py --dry-run
```

### Real run with TikAPI backend

```bash
python run_pipeline.py --backend tikapi --hashtag fyp --profile tiktok --count 30
```

### Real run with Ads backend

```bash
python run_pipeline.py --backend ads --ads-endpoint /v1.3/ad/get/ --advertiser-id 1234567890 --count 30
```

### Upload using generated caption

```bash
python run.py --video "C:\path\to\video.mp4"
```

## Known Issues

- **Login Timeout**: If you are unable to log in within 50 seconds, you may need to increase the wait time in the script.
- **Upload Errors**: The bot includes a retry mechanism, but some errors may still require manual intervention.

## Contributing

If you find a bug or want to contribute to the project, feel free to submit a pull request or open an issue.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
