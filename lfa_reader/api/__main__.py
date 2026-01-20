"""使 API 模块可以通过 python -m lfa_reader.api 运行"""

import uvicorn
from lfa_reader.api.app import app

if __name__ == '__main__':
    uvicorn.run(app, host="0.0.0.0", port=8000)
