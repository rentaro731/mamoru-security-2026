import type {ExplainRequest, ExplainResponse} from ".././types/explain.ts" 


export const explain = async (request:ExplainRequest): Promise<ExplainResponse>=>{

    const respomse = await fetch(
        "http://localhost:8000/api/explain",{
            method: "POST",
            headers: {
                "Content-Type":  "application/json" 
            },
            body:JSON.stringify(request)
        }
    )
    if(!respomse.ok){
        throw new Error("API通信に失敗しました");
    }

    const data:ExplainResponse = await respomse.json()

    return data
}