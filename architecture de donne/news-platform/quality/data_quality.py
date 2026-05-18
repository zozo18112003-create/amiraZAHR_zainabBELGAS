def check_quality(articles):
    issues = []
    valid  = []
    
    for i, art in enumerate(articles):
        errors = []
        
        # Complétude
        if not art.get("title"):
            errors.append("titre manquant")
        if not art.get("scraped_at"):
            errors.append("date manquante")
        if len(art.get("content", "")) < 50:
            errors.append("contenu trop court")
        
        # Cohérence
        if not art.get("url","").startswith("http"):
            errors.append("URL invalide")
        
        if errors:
            issues.append({"index": i, "title": art.get("title",""), "errors": errors})
        else:
            valid.append(art)
    
    print(f"✅ Valides: {len(valid)} | ❌ Problèmes: {len(issues)}")
    for iss in issues[:5]:
        print(f"  Article '{iss['title']}': {', '.join(iss['errors'])}")
    
    return valid, issues