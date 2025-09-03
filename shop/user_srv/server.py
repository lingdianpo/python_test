from datetime import datetime
import logging
import socket
import os
import signal
import sys
import argparse
from concurrent import  futures

import grpc
from loguru import logger

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
from user_srv.proto import user_pb2, user_pb2_grpc
from user_srv.handler.user import UserServicer

def on_exit(signo, frame):
    logger.info('进程中断')
    sys.exit(0)

def get_free_tcp_port() -> int:
    tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp.bind(('127.0.0.1', 0))
    _, port = tcp.getsockname()
    tcp.close()
    return port
def serve():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ip',
                        nargs='?',
                        type=str,
                        default='127.0.0.1',
                        help='binding ip')
    parser.add_argument('--port',
                        nargs='?',
                        type=int,
                        default=0,
                        help='the listening port')
    args = parser.parse_args()

    if args.port == 0:
        port = get_free_tcp_port()
    else:
        port = args.port

    # 获取当前时间
    current_time = datetime.now()

    # 格式化为指定格式
    formatted_time = "logs/user_srv_" + current_time.strftime("%Y-%m-%d") + ".log"

    logger.add(formatted_time)
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_pb2_grpc.add_UserServicer_to_server(UserServicer(), server)
    server.add_insecure_port(f'{args.ip}:{port}')
    # print(f'启动服务：127.0.0.1:50051')

    # 主进程退出信号监听
    """
        windows下支持的信号是有限的：
        SIGINT ctrl+C终端
        SIGTERM kill发出的软件终止
    """
    signal.signal(signal.SIGINT,on_exit)
    signal.signal(signal.SIGTERM,on_exit)

    logger.info(f'启动服务：{args.ip}:{port}')
    server.start()
    server.wait_for_termination()


if __name__ == '__main__':
    logging.basicConfig()
    serve()