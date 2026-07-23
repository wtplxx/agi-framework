"""
L3-L4: Strategy & Planning + Self-Correction Implementation
"""
import logging
import time
from typing import Callable, Any, List, Dict
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Level(Enum):
    L3_STRATEGY = "L3 - Strategy & Planning"
    L4_SELF_CORRECT = "L4 - Self-Correction (Critic)"

@dataclass
class Step:
    name: str
    action: str
    result: str = ""
    error: str = ""
    completed: bool = False

@dataclass 
class Plan:
    goal: str
    steps: List[Step] = field(default_factory=list)
    status: str = "pending"
    contingencies: Dict[str, Any] = field(default_factory=dict)
    
    def add_step(self, name: str, action: str):
        self.steps.append(Step(name=name, action=action))
        logger.info(f"[L3] 添加步骤: {name}")
        
    def mark_completed(self, step_name: str, result: str):
        for step in self.steps:
            if step.name == step_name:
                step.completed = True
                step.result = result
                break
        completed_count = sum(1 for s in self.steps if s.completed)
        if completed_count == len(self.steps):
            self.status = "completed"
            logger.info(f"[L3] 所有步骤完成!")
    
    def progress(self):
        if not self.steps:
            return 0
        return sum(1 for s in self.steps if s.completed) / len(self.steps) * 100

@dataclass
class CriticResult:
    is_valid: bool
    feedback: str
    correction: str = ""

class StrategicAgent:
    """L3+L4 代理：战略规划 + 自我校正"""
    
    def __init__(self):
        self.current_level = Level.L3_STRATEGY
        self.plans_executed = []
        self.errors_logged = defaultdict(int)
        self.corrections_applied = []
        
    def create_plan(self, goal: str, step_defs: List[Dict]) -> Plan:
        """L3: 创建战略计划"""
        plan = Plan(goal=goal)
        for sd in step_defs:
            plan.add_step(sd["name"], sd["action"])
        if "contingency" in sd:
            plan.contingencies = sd["contingency"]
        logger.info(f"[{self.current_level.value}] 创建计划: {plan.goal}")
        logger.info(f"[{self.current_level.value}] 包含{len(plan.steps)}个步骤")
        return plan
    
    def execute_with_planning(self, goal: str, steps: List[Dict], 
                               tool_executor=None) -> Dict:
        """带规划的执行流程"""
        plan = self.create_plan(goal, steps)
        
        for i, step in enumerate(plan.steps):
            logger.info(f"执行第{i+1}/{len(plan.steps)}步: {step.name}")
            
            try:
                # 模拟执行
                if tool_executor:
                    result = tool_executor(step.action)
                else:
                    result = f"模拟结果: 执行了 '{step.action}'"
                    
                plan.mark_completed(step.name, result)
                
            except Exception as e:
                # L4: 自我校正 - 记录错误
                self.errors_logged[step.name] += 1
                logger.warning(f"[{Level.L4_SELF_CORRECT.value}] 错误: {e}")
                
                # 生成校正建议
                correction = self.generate_correction(step.name, str(e))
                plan.status = "error_corrected"
                
                # 记录校正
                self.corrections_applied.append({
                    "step": step.name,
                    "error": str(e),
                    "correction": correction
                })
                
                # 如果同一错误超过3次，升级问题
                if self.errors_logged[step.name] >= 3:
                    logger.critical(f"[L4] 步骤 '{step.name}' 连续失败3次，需要人工介入")
                    return {"status": "failed", "reason": "repeated_failure", "plan": plan}
        
        self.plans_executed.append(plan)
        return {
            "status": "completed" if plan.status == "completed" else "incomplete",
            "progress": plan.progress(),
            "errors_corrected": len(self.corrections_applied)
        }
    
    def generate_correction(self, step_name: str, error: str) -> str:
        """L4: 生成自我校正建议"""
        # 简单的模式匹配校正逻辑
        corrections = {
            "network": "网络错误，尝试使用备用路径或重试",
            "auth": "认证错误，检查凭据或权限",
            "timeout": "超时，考虑增加超时限制或使用异步方式",
            "invalid": "参数无效，重新检查输入格式"
        }
        
        for pattern, correction in corrections.items():
            if pattern.lower() in error.lower():
                return f"{correction} (原错误: {error})"
        
        return f"未知错误类型，建议重新审视执行步骤: {error}"

# 测试代码
if __name__ == "__main__":
    agent = StrategicAgent()
    
    def mock_tool_executor(action: str) -> str:
        """模拟工具执行（含故意错误用于测试L4）"""
        if "失败" in action:
            raise Exception("网络超时错误: connection timeout")
        return f"成功执行: {action}"
    
    # 测试场景
    print("\n=== 测试L3+L4: 带规划和纠错的执行 ===")
    
    test_plan = [
        {"name": "初始化环境", "action": "setup_development_environment"},
        {"name": "配置数据", "action": "configure_database_settings"},
        {"name": "测试模块", "action": "执行测试遇到失败错误"},
        {"name": "部署上线", "action": "deploy_application"}
    ]
    
    result = agent.execute_with_planning(
        "完成系统部署",
        test_plan,
        mock_tool_executor
    )
    
    print(f"\n最终状态: {result['status']}")
    print(f"完成进度: {result['progress']}%")
    print(f"错误已校正: {result['errors_corrected']}")
    
    print("\n错误日志:")
    for step, count in agent.errors_logged.items():
        print(f"  {step}: 出错{count}次")
        
    print("\n校正记录:")
    for corr in agent.corrections_applied:
        print(f"  {corr['step']}: {corr['correction']}")
