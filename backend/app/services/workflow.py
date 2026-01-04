from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..models import Item, ItemStatus, Chunk, Summary, SummaryType, SourceType
from ..database import AsyncSessionLocal
from .youtube import get_video_metadata, download_audio
from .transcription import transcribe_audio
from .rag import chunk_text, generate_embeddings
from .summarizer import summarize_chunks
import os

async def process_youtube_item(item_id: int):
    async with AsyncSessionLocal() as db:
        try:
            # 1. Get Item
            result = await db.execute(select(Item).where(Item.id == item_id))
            item = result.scalar_one_or_none()
            if not item:
                return

            item.status = ItemStatus.PROCESSING
            await db.commit()

            # 2. Fetch Metadata & Download
            # Metadata might be already fetched or we fetch again to be sure
            metadata = get_video_metadata(item.source_url)
            if metadata:
                item.title = metadata.get("title")
                item.author = metadata.get("author")
                item.duration = metadata.get("duration")
                item.source_id = metadata.get("source_id")
            
            audio_path = download_audio(item.source_url)
            if not audio_path:
                raise Exception("Failed to download audio")
            
            item.content_path = audio_path
            await db.commit()

            # 3. Transcribe
            transcript = transcribe_audio(audio_path)
            item.transcript = transcript
            await db.commit()

            # 4. Chunk & Embed
            chunks_text = chunk_text(transcript)
            embeddings = generate_embeddings(chunks_text)
            
            for i, text in enumerate(chunks_text):
                chunk = Chunk(
                    item_id=item.id,
                    content=text,
                    embedding=embeddings[i]
                    # start_time/end_time would require timestamped transcript from Whisper
                )
                db.add(chunk)
            
            # 5. Summarize
            # Generate Short Summary
            short_summary_text = summarize_chunks(chunks_text, SummaryType.SHORT)
            short_summary = Summary(
                item_id=item.id,
                summary_type=SummaryType.SHORT,
                content=short_summary_text
            )
            db.add(short_summary)

            # Generate Medium Summary
            medium_summary_text = summarize_chunks(chunks_text, SummaryType.MEDIUM)
            medium_summary = Summary(
                item_id=item.id,
                summary_type=SummaryType.MEDIUM,
                content=medium_summary_text
            )
            db.add(medium_summary)

            item.status = ItemStatus.COMPLETED
            await db.commit()
            
            # Cleanup audio file? Maybe keep it for now.
            # os.remove(audio_path)

        except Exception as e:
            print(f"Error processing item {item_id}: {e}")
            item.status = ItemStatus.FAILED
            await db.commit()
