#!/usr/bin/env python3
"""
Command Line Interface for RunScheduler Agent
"""
import click
import json
from datetime import datetime, date
from typing import Optional

from src.run_scheduler import RunSchedulerAgent
from src.models import UserPreferences, RunStatus


@click.group()
@click.pass_context
def cli(ctx):
    """RunScheduler Agent - AI-powered 10K run planning and tracking"""
    ctx.ensure_object(dict)
    ctx.obj['agent'] = RunSchedulerAgent()


@cli.command()
@click.option('--target-runs', '-t', default=10, help='Target number of runs to plan')
@click.option('--preferred-times', '-pt', multiple=True, default=['07:00', '18:00'], 
              help='Preferred run times (can specify multiple)')
@click.option('--preferred-days', '-pd', multiple=True, 
              default=['monday', 'wednesday', 'friday', 'saturday'],
              help='Preferred days for runs')
@click.option('--max-distance', '-max', default=15.0, help='Maximum run distance in km')
@click.option('--min-distance', '-min', default=5.0, help='Minimum run distance in km')
@click.option('--locations', '-l', multiple=True, default=['Central Park', 'Local trails'],
              help='Preferred run locations')
@click.pass_context
def plan(ctx, target_runs, preferred_times, preferred_days, max_distance, min_distance, locations):
    """Create a new AI-powered run plan"""
    agent = ctx.obj['agent']
    
    # Set user preferences
    preferences = UserPreferences(
        preferred_run_times=list(preferred_times),
        preferred_days=list(preferred_days),
        max_distance=max_distance,
        min_distance=min_distance,
        location_preferences=list(locations)
    )
    
    agent.set_user_preferences(preferences)
    
    # Create plan
    click.echo(f"🤖 Creating AI-powered run plan for {target_runs} runs...")
    plan = agent.create_run_plan(target_runs)
    
    # Optimize schedule
    click.echo("📅 Optimizing schedule based on calendar availability...")
    agent.optimize_schedule()
    
    # Display summary
    agent.display_plan_summary()
    
    click.echo(f"\n✅ Created plan with {len(plan.runs)} runs!")


@cli.command()
@click.pass_context
def status(ctx):
    """Show current plan status and statistics"""
    agent = ctx.obj['agent']
    
    if not agent.current_plan:
        click.echo("❌ No current plan available. Create one with 'plan' command.")
        return
    
    agent.display_plan_summary()
    
    # Show statistics
    stats = agent.get_statistics()
    click.echo("\n📊 STATISTICS:")
    click.echo(f"   Total runs logged: {stats.get('total_runs', 0)}")
    click.echo(f"   Completed runs: {stats.get('completed_runs', 0)}")
    click.echo(f"   Total distance: {stats.get('total_distance', 0):.1f} km")
    click.echo(f"   Average distance: {stats.get('avg_distance', 0):.1f} km")


@cli.command()
@click.argument('run_id')
@click.pass_context
def register(ctx, run_id):
    """Register for a specific race"""
    agent = ctx.obj['agent']
    
    if agent.register_for_race(run_id):
        click.echo(f"✅ Successfully registered for race: {run_id}")
    else:
        click.echo(f"❌ Failed to register for race: {run_id}")


@cli.command()
@click.argument('run_id')
@click.option('--distance', '-d', type=float, help='Actual distance completed')
@click.option('--notes', '-n', help='Notes about the run')
@click.pass_context
def complete(ctx, run_id, distance, notes):
    """Mark a run as completed"""
    agent = ctx.obj['agent']
    
    if agent.complete_run(run_id, distance, notes):
        click.echo(f"🏆 Successfully completed run: {run_id}")
    else:
        click.echo(f"❌ Failed to complete run: {run_id}")


@cli.command()
@click.option('--days', '-d', default=7, help='Number of days ahead to show')
@click.pass_context
def upcoming(ctx, days):
    """Show upcoming runs"""
    agent = ctx.obj['agent']
    
    upcoming_runs = agent.get_upcoming_runs(days)
    
    if not upcoming_runs:
        click.echo(f"📅 No upcoming runs in the next {days} days")
        return
    
    click.echo(f"📅 UPCOMING RUNS (Next {days} days):")
    for run in upcoming_runs:
        status_emoji = "📝" if run.status == RunStatus.PLANNED else "✅"
        type_emoji = "🏃" if run.run_type.value == "training" else "🏁"
        click.echo(f"{status_emoji} {type_emoji} {run.date} {run.time} - {run.name} ({run.distance}km) - {run.location}")


@cli.command()
@click.pass_context
def log(ctx):
    """Log all runs to Google Sheets"""
    agent = ctx.obj['agent']
    
    if agent.log_all_runs():
        click.echo("✅ Successfully logged all runs to Google Sheets")
    else:
        click.echo("❌ Failed to log runs to Google Sheets")


@cli.command()
@click.pass_context
def optimize(ctx):
    """Optimize the current schedule based on calendar availability"""
    agent = ctx.obj['agent']
    
    if not agent.current_plan:
        click.echo("❌ No current plan to optimize. Create one with 'plan' command.")
        return
    
    agent.optimize_schedule()
    click.echo("✅ Schedule optimized based on calendar availability")


@cli.command()
@click.pass_context
def sample_data(ctx):
    """Generate sample race and training data"""
    agent = ctx.obj['agent']
    
    data = agent.generate_sample_data()
    click.echo(f"✅ Generated {data['total_events']} sample events")
    click.echo("📁 Saved to sample_data.json")


@cli.command()
@click.option('--format', '-f', type=click.Choice(['json', 'table']), default='table',
              help='Output format')
@click.pass_context
def export(ctx, format):
    """Export current plan data"""
    agent = ctx.obj['agent']
    
    if not agent.current_plan:
        click.echo("❌ No current plan to export. Create one with 'plan' command.")
        return
    
    if format == 'json':
        plan_data = {
            'plan': agent.current_plan.dict(),
            'statistics': agent.get_statistics(),
            'exported_at': datetime.now().isoformat()
        }
        
        filename = f"run_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(plan_data, f, indent=2, default=str)
        
        click.echo(f"📁 Exported plan to {filename}")
    else:
        agent.display_plan_summary()


if __name__ == '__main__':
    cli()
