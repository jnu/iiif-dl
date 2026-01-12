from io import BytesIO

from PIL import Image
import requests
import rich.progress



def generate_tiles(width: int, height: int, tw: int, th: int):
    """Generate tiles for a given image."""
    for x in range(0, width, tw):
        for y in range(0, height, th):
            w = min(tw, width - x)
            h = min(th, height - y)
            yield x, y, w, h


def compute_tile_data(width: int, height: int, tw: int, th: int):
    """Compute the tile data for a given image."""
    tiles = list(generate_tiles(width, height, tw, th))

    full_height = sum(h for x, _, _, h in tiles if x == 0)
    full_width = sum(w for _, y, w, _ in tiles if y == 0)

    return full_width, full_height, tiles


def iiif_download(img_id: str, tw: int = 1024, th: int = 1024):
    """Download a high res image from the IIIF server."""
    base_url = f"https{img_id}"

    info_url = f"{base_url}/info.json"
    response = requests.get(info_url)
    response.raise_for_status()
    info = response.json()

    width = info["width"]
    height = info["height"]
    
    fw, fh, tiles = compute_tile_data(width, height, tw, th)

    image = Image.new("RGB", (fw, fh))

    for x, y, w, h in rich.progress.track(tiles, description="Downloading tiles"):
        url = f"{base_url}/{x},{y},{w},{h}/{w},/0/default.jpg"
        response = requests.get(url)
        response.raise_for_status()
        tile = Image.open(BytesIO(response.content))
        image.paste(tile, (x, y))

    return image


if __name__ == "__main__":
    # Example: Sanborn Insurance of Saugus, CA
    saugus = "://higimage.com/fullres_images/00842_1929/9/0001.jpg"
    img = iiif_download(saugus)
    img.save("saugus.jpg")