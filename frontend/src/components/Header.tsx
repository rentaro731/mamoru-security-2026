import styles from "./css/header.module.css"

export const Header = ()=>{
    return(
        <header className={styles.header}>
            <div className={styles.container}>
            <h1 className={styles.title}>守る 〜セキュリティ2026〜</h1>

            <p className={styles.description}>
            難しいセキュリティ診断を、わかりやすく。
          </p>

            </div>
        </header>
    )
    
}