from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_hashed_password(password: str):
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


"""
https://github.com/pyca/bcrypt/issues/1082

升级到 bcrypt 5.0.0 后，Passlib 的 bcrypt 后端（passlib[bcrypt]==1.7.4）开始出现错误，并显示一个误导性的错误信息：
ValueError: 密码长度不能超过 72 字节，必要时请手动截断（例如 my_password[:72]）。
即使是很短的密码（例如“mypassword”，10 字节）也会出现此问题。
相同的代码在 bcrypt 4.3.0 下可以正常工作。
实际原因是 bcrypt 5.0.0 移除了about属性，导致 Passlib 的后端检测失败。


临时解决方法：
在 requirements.txt 中指定 bcrypt 版本：

passlib[bcrypt]==1.7.4
bcrypt==4.3.0

import bcrypt

解决办法：
def hash_password(password: str) -> str:
    # Hash a password using bcrypt
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed: str) -> bool:
    # Verify a password against its hash
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed.encode("utf-8"),
    )
"""