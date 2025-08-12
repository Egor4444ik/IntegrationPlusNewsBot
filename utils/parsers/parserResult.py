class ParsingData:

    @classmethod
    def result(cls, timestamp):
        return {
            "timestamp": timestamp.isoformat(),
            "success": False,
            "new_data": []#ParsingData.product_data()
        }

    @classmethod
    def product_data(cls):
        return {
            "new_name": None,     # str
            "new": None,       # str
        }