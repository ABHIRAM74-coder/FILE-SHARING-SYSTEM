class FileManager:

    @staticmethod
    def validate(file_bytes):
        return len(file_bytes) > 0

    @staticmethod
    def metadata(file_bytes):
        return {
            "size_kb": round(len(file_bytes) / 1024, 2),
            "size_mb": round(len(file_bytes) / (1024*1024), 2),
            "total_bytes": len(file_bytes)
        }
