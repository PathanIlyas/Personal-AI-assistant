from typing import Optional, Dict, List
from database.session import get_db_session
from database.models.memory import LongTermMemory
from utils.logger import get_logger

logger = get_logger("memory_engine")

class MemoryEngine:
    def store_memory(self, key: str, value: str, category: str = "general") -> bool:
        """Stores or updates a semantic long-term memory."""
        try:
            key_clean = key.lower().strip()
            with get_db_session() as db:
                memory = db.query(LongTermMemory).filter(LongTermMemory.key == key_clean).first()
                if memory:
                    memory.value = value
                    memory.category = category
                    logger.info(f"Updated memory: {key_clean} -> {value[:30]}")
                else:
                    memory = LongTermMemory(key=key_clean, value=value, category=category)
                    db.add(memory)
                    logger.info(f"Created new memory: {key_clean} -> {value[:30]}")
            return True
        except Exception as e:
            logger.error(f"Failed to store memory: {e}")
            return False

    def retrieve_memory(self, key: str) -> Optional[str]:
        """Retrieves a specific semantic long-term memory by key."""
        try:
            key_clean = key.lower().strip()
            with get_db_session() as db:
                memory = db.query(LongTermMemory).filter(LongTermMemory.key == key_clean).first()
                if memory:
                    return memory.value
            return None
        except Exception as e:
            logger.error(f"Failed to retrieve memory for key {key}: {e}")
            return None

    def search_memories(self, query: str) -> List[Dict[str, str]]:
        """Searches memories containing query string in keys, values, or category."""
        try:
            q = f"%{query.lower().strip()}%"
            with get_db_session() as db:
                results = db.query(LongTermMemory).filter(
                    (LongTermMemory.key.like(q)) | 
                    (LongTermMemory.value.like(q)) | 
                    (LongTermMemory.category.like(q))
                ).all()
                return [{"key": m.key, "value": m.value, "category": m.category} for m in results]
        except Exception as e:
            logger.error(f"Failed to search memories: {e}")
            return []

    def get_all_memories(self) -> List[Dict[str, str]]:
        """Returns all semantic memories currently stored."""
        try:
            with get_db_session() as db:
                memories = db.query(LongTermMemory).all()
                return [{"key": m.key, "value": m.value, "category": m.category} for m in memories]
        except Exception as e:
            logger.error(f"Failed to retrieve all memories: {e}")
            return []

    def delete_memory(self, key: str) -> bool:
        """Deletes a memory entry by its key."""
        try:
            key_clean = key.lower().strip()
            with get_db_session() as db:
                memory = db.query(LongTermMemory).filter(LongTermMemory.key == key_clean).first()
                if memory:
                    db.delete(memory)
                    logger.info(f"Deleted memory: {key_clean}")
                    return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete memory: {e}")
            return False

# Global Instance
memory_engine = MemoryEngine()
