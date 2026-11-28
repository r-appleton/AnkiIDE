import json
import logging

from PySide6.QtCore import QThread, Signal, QProcess, Slot


# the async stream monitor (QThread), 1 per external language server
class Worker(QThread):
    message_received = Signal(dict)

    def __init__(self, command: list, parent=None):
        super().__init__(parent)
        self.command = command
        self._buffer = bytearray()  # Accumulates incomplete OS stream chunks
        self.process = QProcess(self)

        # connect Qt's native asynchronous byte reader signals
        self.process.readyReadStandardOutput.connect(self.read_stdout)
        self.process.readyReadStandardError.connect(self.read_stderr)

        # start the binary process
        self.process.start(command[0], command[1:])

    @Slot()
    def read_stdout(self):
        # append all newly arrived bytes into our persistent buffer
        self._buffer.extend(self.process.readAllStandardOutput().data())

        # loop while we have complete LSP packets in the buffer
        while True:
            header_end = self._buffer.find(b'\r\n\r\n')
            if header_end == -1:
                break  # full header hasn't arrived yet; wait for next signal

            # parse Content-Length from the header block
            header_text = self._buffer[:header_end].decode('utf-8', errors='ignore')
            content_length = 0
            for line in header_text.split('\r\n'):
                if line.lower().startswith('content-length:'):
                    content_length = int(line.split(':')[1].strip())
                    break

            body_start = header_end + 4
            body_end = body_start + content_length

            # wait if the full JSON body hasn't finished arriving yet
            if len(self._buffer) < body_end:
                break

            # extract the complete JSON payload and remove it from the buffer
            body_bytes = bytes(self._buffer[body_start:body_end])
            del self._buffer[:body_end]

            if content_length > 0:
                payload = json.loads(body_bytes.decode('utf-8'))
                logging.debug(f'lsp worker: received: {payload}')
                self.message_received.emit(payload)

    @Slot()
    def read_stderr(self):
        err_data = self.process.readAllStandardError().data().decode('utf-8')
        if err_data.strip():
            logging.error(f'[Biome Error Output]: {err_data.strip()}')

    def send_payload(self, payload: dict):
        body = json.dumps(payload)
        logging.debug(f'lsp worker: sent payload: {body}')
        message = f'Content-Length: {len(body)}\r\n\r\n{body}'
        self.process.write(message.encode('utf-8'))

    def stop(self):
        if self.process.state() == QProcess.ProcessState.Running:
            self.process.terminate()
            self.process.waitForFinished(1000)
        self.quit()