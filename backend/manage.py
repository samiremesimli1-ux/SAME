import argparse,getpass
from .launch import setup_env
setup_env()
from .db import db,init,create_user,audit,now
def main():
    p=argparse.ArgumentParser(description="Sünbül offline administration")
    sub=p.add_subparsers(dest="command",required=True)
    add=sub.add_parser("create-user");add.add_argument("--role",choices=["teacher","student","reviewer","admin"],required=True);add.add_argument("--email",required=True);add.add_argument("--name",required=True)
    sub.add_parser("list-users")
    reset=sub.add_parser("reset-password");reset.add_argument("--email",required=True)
    args=p.parse_args();init()
    if args.command=="list-users":
        with db() as c:
            for u in c.execute("SELECT name,email,role FROM users"):print(u["name"],u["email"],u["role"])
        return
    password=getpass.getpass("Şifrə (minimum 10 simvol): ")
    if len(password)<10:raise SystemExit("Şifrə çox qısadır.")
    with db(True) as c:
        if args.command=="create-user":
            id=create_user(c,args.email,args.name,args.role,password); audit(c,id,"cli_create",id)
        else:
            import secrets
            from .db import password_hash
            salt=secrets.token_hex(16);r=c.execute("SELECT id FROM users WHERE email=?",(args.email.lower(),)).fetchone()
            if not r:raise SystemExit("Hesab tapılmadı.")
            c.execute("UPDATE users SET salt=?,password=? WHERE id=?",(salt,password_hash(password,salt),r["id"]));c.execute("DELETE FROM sessions WHERE user_id=?",(r["id"],));audit(c,r["id"],"cli_reset",r["id"])
    print("Hazırdır.")
if __name__=="__main__":main()
