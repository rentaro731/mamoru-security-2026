import type {ExplainResponse} from ".././types/explain"
import styles from "./css/explainResult.module.css"
import { UrgencyBadge } from "./UrgencyBadge"


type ExplainResultProps = {
    result : ExplainResponse | null
}

export const ExplainResult =({result}:ExplainResultProps)=>{



    return(
        <>
        <section className={styles.container}>
            <h2>セキュリティ診断の解説結果</h2>

            <h3>症状</h3>
            <p>{result?.symptom ?? "未診断"}</p>

            <h3>放置すると</h3>
            <p>{result?.if_left ?? "未診断"}</p>

            <h3>急ぎ具合</h3>
            <UrgencyBadge urgency={result?.urgency}/>

            <h3>処方箋</h3>
            <p>{result?.prescription ?? "未診断"}</p>

            <div className={styles.reminder}>
                <h3>念のため</h3>
                <p>異常が見つからなかったことは、安全という意味ではありません。</p>
            </div>


        </section>
        
        
        </>
    )
}