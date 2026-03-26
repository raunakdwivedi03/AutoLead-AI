from graph import graph

if __name__ == "__main__":
    result = graph.invoke({
        "leads": [],
        "current_lead": {},
        "score": 0,
        "reason": "",
        "pitch": ""
    })

    print("\n✅ FINAL OUTPUT:\n")
    print(result)