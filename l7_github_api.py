"""
L7 Emergent Agenda - GitHub API Integration
利用GitHub API发现技术趋势和个性化机会。
"""
import json
import time
import urllib.request
import urllib.parse
from typing import List, Dict, Optional
from dataclasses import dataclass, field


@dataclass
class Opportunity:
    title: str
    description: str
    potential_value: str
    recommended_action: str
    confidence: float  # 0-1
    source: str
    tags: List[str] = field(default_factory=list)


def github_get(url_path: str, headers: dict, timeout: int = 15) -> Optional[dict]:
    """通用GET请求，自动处理rate limit"""
    url = f"https://api.github.com{url_path}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 403 and "rate limit" in str(e.reason).lower():
            print("  [WARN] Rate limited, waiting 60s...")
            time.sleep(60)
            return github_get(url_path, headers, timeout)
        print(f"  [ERROR] {e.code} {e.reason}")
        return None
    except Exception as e:
        print(f"  [ERROR] {e}")
        return None


class GitHubTrendAnalyzer:
    def __init__(self, token: Optional[str] = None):
        self.headers = {"Accept": "application/vnd.github+json"}
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def get_trending_python_repos(self) -> List[Dict]:
        """获取Python热门仓库（近似trending）"""
        q = "stars:>500 pushed:>2024-01-01 language:python"
        # GitHub Search API用空格分隔条件，urllib urlencode会把>变成%3E导致422
        # 改用原始URL手动构建
        encoded_q = q.replace(" ", "+").replace(">", "%3E")
        path = f"/search/repositories?q={encoded_q}&sort=stars&order=desc&per_page=10"
        data = github_get(path, self.headers)
        if not data:
            return []
        repos = []
        for item in data.get("items", []):
            repos.append({
                "name": item["full_name"],
                "stars": item["stargazers_count"],
                "forks": item["forks_count"],
                "language": item.get("language", "Unknown"),
                "description": item.get("description", ""),
                "topics": item.get("topics", []),
                "url": item["html_url"],
            })
        return repos

    def discover_opportunities(self, target_language: str = "python", career_focus: List[str] = None) -> List[Opportunity]:
        """L7核心方法：综合发现机会"""
        opportunities = []

        # === 信号1: 从GitHub Trending发现行业热点 ===
        trending = self.get_trending_python_repos()
        if trending and trending[0]:
            top = trending[0]
            opportunities.append(Opportunity(
                title=f"生态热点: {top['name']} Stars {top['stars']}",
                description=f"{top.get('description', '')}\n话题标签: {', '.join(top.get('topics', ['无'])) or '无'}",
                potential_value="紧跟技术趋势提升行业竞争力约30%",
                recommended_action=f"调研{top['name']}架构设计，学习其核心技术栈",
                confidence=0.85,
                source="github_trending",
                tags=top.get("topics", [])[:5] or ["python", "trending"],
            ))

        # === 信号2: 通用职业发展机会 ===
        opportunities.append(Opportunity(
            title="建立个人技术品牌",
            description="开源贡献和技术博客是IT运维人员职业跃迁的关键杠杆。",
            potential_value="良好的技术品牌可使职业发展速度提升2-3倍",
            recommended_action="每周至少提交1个PR到相关开源项目，每月写2篇技术文章",
            confidence=0.9,
            source="career_analysis",
            tags=["brand", "career-growth", target_language],
        ))

        opportunities.append(Opportunity(
            title="加入云原生/自动化运维工具链建设",
            description="基础设施即代码、GitOps、可观测性是目前运维领域最核心的3大方向，市场需求持续增长且薪资溢价明显。",
            potential_value="掌握该领域可使运维岗位薪资提升40-60%",
            recommended_action="选择1-2个方向深入学习：Terraform+K8s | Prometheus+OpenTelemetry | ArgoCD/GitOps",
            confidence=0.85,
            source="industry_analysis",
            tags=["cloud-native", "devops", "career"],
        ))

        # === 信号3: 技能缺口分析（基于你的技术栈推断） ===
        known_skills = {"springboot", "mysql", "linux", "fisco-bcos", "java"}
        modern_ops = {
            "kubernetes": ("容器编排", "50%+", "中"),
            "docker": ("容器化部署", "30%+", "低"),
            "terraform": ("IaC基础设施即代码", "40%+", "中"),
            "prometheus": ("监控告警系统", "35%+", "低"),
            "github-actions": ("CI/CD自动化", "25%+", "低"),
            "python": ("运维脚本/自动化工具开发", "20%+", "低"),
        }
        for skill, (desc, premium, barrier) in modern_ops.items():
            opportunities.append(Opportunity(
                title=f"技能缺口: {skill.title().replace('-', ' ').title()}",
                description=f"{desc} — 入门难度{barrier}，薪资溢价{premium}",
                potential_value=f"掌握后可获得{premium}薪资提升",
                recommended_action="官方文档 → 实战项目 → GitHub开源贡献",
                confidence=0.75,
                source="skill_gap_analysis",
                tags=["skill-gap", skill, "career"],
            ))

        # === 信号4: 基于用户关注领域的深度建议 ===
        if career_focus:
            for focus in career_focus:
                opportunities.append(Opportunity(
                    title=f"深耕领域: {focus}",
                    description=f"在{focus}方向建立专业壁垒",
                    potential_value=f"成为{focus}领域的专家型人才",
                    recommended_action=f"阅读经典书籍 + 参与相关开源项目",
                    confidence=0.6,
                    source="career_focus_analysis",
                    tags=["deep-dive", focus.lower()],
                ))

        opportunities.sort(key=lambda x: x.confidence, reverse=True)
        return opportunities


if __name__ == "__main__":
    import sys
    token = sys.argv[1] if len(sys.argv) > 1 else ""
    
    print("=" * 60)
    print("L7 Emergent Agenda - GitHub API 集成测试")
    print("=" * 60)
    
    analyzer = GitHubTrendAnalyzer(token or None)
    
    print("\n=== GitHub Trending (Python热门仓库) ===")
    trending = analyzer.get_trending_python_repos()
    if trending:
        for r in trending[:5]:
            print(f"  ⭐{r['stars']}  {r['name']}")
            print(f"     {r.get('description') or '(无描述)'}")
            topics = ', '.join(r.get('topics', [])) or '无'
            print(f"     话题: {topics}")
            print()
    else:
        print("  (无数据)")

    print(">>> 综合机会发现...\n")
    opportunities = analyzer.discover_opportunities(
        target_language="python",
        career_focus=["区块链应用", "DevOps"]
    )
    
    for i, opp in enumerate(opportunities, 1):
        print(f"{'─'*55}")
        print(f"  #{i} [{opp.source}] (置信度: {opp.confidence:.0%})")
        print(f"  {'─'*55}")
        print(f"  标题:   {opp.title}")
        print(f"  描述:   {opp.description}")
        print(f"  价值:   {opp.potential_value}")
        print(f"  建议:   {opp.recommended_action}")
        if opp.tags:
            print(f"  标签:   {', '.join(opp.tags)}")
        print()
